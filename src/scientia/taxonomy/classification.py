from dataclasses import dataclass

from scientia.core.database import connect

from scientia.core.permissions import Permissions, check_permission
from scientia.taxonomy.domains import Domain

from scientia.library.documents import record_document_event
from scientia.taxonomy.domains import (
    ensure_document_domains_table,
    ensure_domains_table,
)


@dataclass(frozen=True)
class DomainSuggestion:
    domain_id: int
    domain_name: str
    score: int
    matched_keywords: tuple[str, ...]


def suggest_domains(
    text: str,
    domains: list[Domain],
    config=None,
    permissions: Permissions | None = None,
) -> list[DomainSuggestion]:
    check_permission(permissions or Permissions(), "taxonomy:read")

    text = text.lower()
    suggestions: list[DomainSuggestion] = []

    keyword_groups = {
        "physique": ("physique", "mecanique", "energie", "force"),
        "chimie": ("chimie", "molecule", "reaction", "atome"),
        "mathematiques": ("mathematiques", "equation", "theoreme", "calcul"),
        "biologie": ("biologie", "cellule", "adn", "organisme"),
    }

    for domain in domains:
        domain_name = domain.name.lower()
        keywords = keyword_groups.get(domain_name, (domain_name,))

        matched_keywords = tuple(
            keyword
            for keyword in keywords
            if keyword in text
        )

        if matched_keywords:
            suggestions.append(
                DomainSuggestion(
                    domain_id=domain.id,
                    domain_name=domain.name,
                    score=len(matched_keywords),
                    matched_keywords=matched_keywords,
                )
            )

    return sorted(
        suggestions,
        key=lambda suggestion: (-suggestion.score, suggestion.domain_name),
    )

def correct_document_classification(
    document_id: int,
    domain_ids: list[int],
    reason: str,
    config=None,
    permissions: Permissions | None = None,
) -> list[int]:
    check_permission(permissions or Permissions(), "taxonomy:write")

    if not reason.strip():
        raise ValueError("La raison de la correction est obligatoire")

    connection = connect(config)

    try:
        ensure_domains_table(connection)
        ensure_document_domains_table(connection)

        for domain_id in domain_ids:
            domain = connection.execute(
                "SELECT id FROM domains WHERE id = ?",
                (domain_id,),
            ).fetchone()

            if domain is None:
                raise ValueError(f"Domaine introuvable : {domain_id}")

        connection.execute(
            "DELETE FROM document_domains WHERE document_id = ?",
            (document_id,),
        )

        for domain_id in domain_ids:
            connection.execute(
                """
                INSERT INTO document_domains (document_id, domain_id)
                VALUES (?, ?)
                """,
                (document_id, domain_id),
            )

        connection.commit()

        record_document_event(
            connection,
            document_id,
            "classification corrigée",
            reason.strip(),
        )

        return domain_ids
    finally:
        connection.close()

CLASSIFICATION_EVENT_TYPES = {
    "classification corrigée",
}


def get_classification_history(
    document_id: int,
    config=None,
) -> list:
    connection = connect(config)

    try:
        rows = connection.execute(
            """
            SELECT id, document_id, event_type, detail, created_at
            FROM document_history
            WHERE document_id = ?
              AND event_type IN ('classification corrigée')
            ORDER BY created_at ASC, id ASC
            """,
            (document_id,),
        ).fetchall()

        return [
            {
                "id": row[0],
                "document_id": row[1],
                "event_type": row[2],
                "detail": row[3],
                "created_at": row[4],
            }
            for row in rows
        ]
    finally:
        connection.close()
