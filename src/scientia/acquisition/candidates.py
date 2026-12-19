import re
import unicodedata
from dataclasses import dataclass
from sqlite3 import Connection

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission
from scientia.web.openalex import Candidate

STATUSES = (
    "suggéré",
    "déjà en bibliothèque",
    "ouvert disponible",
    "à acquérir",
    "téléchargé",
    "en salle d'attente",
    "en attente",
    "refusé",
)

_DOI_PREFIXES = ("https://doi.org/", "http://doi.org/", "doi:")

_SELECT = (
    "SELECT id, title, authors, year, work_type, doi, citations, oa_status, "
    "license, version, pdf_url, landing_url, status, note, suggested_at "
    "FROM acquisition_candidates"
)


@dataclass(frozen=True)
class StoredCandidate:
    id: int
    title: str
    authors: str
    year: int | None
    work_type: str
    doi: str | None
    citations: int
    oa_status: str | None
    license: str | None
    version: str | None
    pdf_url: str | None
    landing_url: str | None
    status: str
    note: str
    suggested_at: str


@dataclass(frozen=True)
class SaveResult:
    added: int
    skipped: int


def normalize_title(title: str) -> str:
    decomposed = unicodedata.normalize("NFKD", title.casefold())
    letters = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(re.sub(r"[^a-z0-9]+", " ", letters).split())


def normalize_doi(doi: str | None) -> str | None:
    if not doi:
        return None
    value = doi.strip().lower()
    for prefix in _DOI_PREFIXES:
        value = value.removeprefix(prefix)
    return value or None


def _is_known(
    connection: Connection,
    openalex_id: str,
    doi: str | None,
    title_key: str,
    year: int | None,
) -> bool:
    if openalex_id and connection.execute(
        "SELECT 1 FROM acquisition_candidates WHERE openalex_id = ?",
        (openalex_id,),
    ).fetchone():
        return True
    if doi and connection.execute(
        "SELECT 1 FROM acquisition_candidates WHERE doi = ?", (doi,)
    ).fetchone():
        return True
    row = connection.execute(
        "SELECT 1 FROM acquisition_candidates "
        "WHERE title_normalized = ? AND year IS ?",
        (title_key, year),
    ).fetchone()
    return row is not None


def save_candidates(
    found: list[Candidate],
    config=None,
    permissions: Permissions | None = None,
) -> SaveResult:
    check_permission(permissions or Permissions(), "acquisition:suggest")

    connection = connect(config)
    added = 0
    skipped = 0

    try:
        for item in found:
            doi = normalize_doi(item.doi)
            title_key = normalize_title(item.title)
            if _is_known(connection, item.openalex_id, doi, title_key, item.year):
                skipped += 1
                continue
            connection.execute(
                """
                INSERT INTO acquisition_candidates (
                    openalex_id, title, title_normalized, authors, year,
                    work_type, doi, citations, oa_status, license, version,
                    pdf_url, landing_url
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item.openalex_id,
                    item.title,
                    title_key,
                    "; ".join(item.authors),
                    item.year,
                    item.work_type,
                    doi,
                    item.citations,
                    item.oa_status,
                    item.license,
                    item.version,
                    item.pdf_url,
                    item.landing_url,
                ),
            )
            added += 1
        connection.commit()
    finally:
        connection.close()

    return SaveResult(added=added, skipped=skipped)


def list_candidates(
    status: str | None = None,
    config=None,
) -> list[StoredCandidate]:
    if status is not None and status not in STATUSES:
        raise ValueError(f"Statut inconnu : {status}")

    connection = connect(config)

    try:
        if status is None:
            rows = connection.execute(_SELECT + " ORDER BY id").fetchall()
        else:
            rows = connection.execute(
                _SELECT + " WHERE status = ? ORDER BY id", (status,)
            ).fetchall()
    finally:
        connection.close()

    return [StoredCandidate(*row) for row in rows]

def mark_library_matches(
    config=None,
    permissions: Permissions | None = None,
) -> int:
    check_permission(permissions or Permissions(), "acquisition:suggest")

    connection = connect(config)

    try:
        titles = {
            normalize_title(row[0])
            for row in connection.execute(
                "SELECT title FROM documents WHERE title IS NOT NULL"
            ).fetchall()
        }
        titles.discard("")
        rows = connection.execute(
            "SELECT id, title_normalized FROM acquisition_candidates "
            "WHERE status IN ('suggéré', 'ouvert disponible', 'à acquérir')"
        ).fetchall()
        matched = [(row[0],) for row in rows if row[1] in titles]
        connection.executemany(
            "UPDATE acquisition_candidates "
            "SET status = 'déjà en bibliothèque' WHERE id = ?",
            matched,
        )
        connection.commit()
    finally:
        connection.close()

    return len(matched)

MISSING_STATUSES = ("suggéré", "ouvert disponible", "à acquérir")


def refresh_availability(
    config=None,
    permissions: Permissions | None = None,
) -> int:
    check_permission(permissions or Permissions(), "acquisition:suggest")

    connection = connect(config)

    try:
        cursor = connection.execute(
            "UPDATE acquisition_candidates SET status = CASE "
            "WHEN pdf_url LIKE 'https://%' THEN 'ouvert disponible' "
            "ELSE 'à acquérir' END WHERE status = 'suggéré'"
        )
        connection.commit()
        changed = cursor.rowcount
    finally:
        connection.close()

    return changed


def list_missing(config=None) -> list[StoredCandidate]:
    connection = connect(config)

    try:
        rows = connection.execute(
            _SELECT + " WHERE status IN (?, ?, ?) ORDER BY id",
            MISSING_STATUSES,
        ).fetchall()
    finally:
        connection.close()

    return [StoredCandidate(*row) for row in rows]

def get_candidate(candidate_id: int, config=None) -> StoredCandidate | None:
    connection = connect(config)

    try:
        row = connection.execute(
            _SELECT + " WHERE id = ?", (candidate_id,)
        ).fetchone()
    finally:
        connection.close()

    return StoredCandidate(*row) if row else None
