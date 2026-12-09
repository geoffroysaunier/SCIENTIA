import hashlib
import sqlite3
from dataclasses import dataclass
from pathlib import Path

from scientia.core.database import connect
from scientia.core.permissions import (
    Permissions,
    check_permission,
)
from scientia.library.import_errors import record_import_error


@dataclass(frozen=True)
class ImportedDocument:
    id: int
    title: str | None
    file_path: Path
    file_hash: str
    file_type: str
    status: str


def compute_file_hash(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def detect_file_type(path: Path) -> str:
    return path.suffix.lower().lstrip(".") or "unknown"


class DuplicateDocumentError(ValueError):
    pass


def import_document(
    file_path: Path,
    title: str | None = None,
    config=None,
    permissions: Permissions | None = None,
) -> ImportedDocument:
    check_permission(permissions or Permissions(), "library:import")

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    file_hash = compute_file_hash(file_path)
    file_type = detect_file_type(file_path)
    connection = connect(config)

    try:
        existing = connection.execute(
            "SELECT id FROM documents WHERE file_hash = ?",
            (file_hash,),
        ).fetchone()

        if existing:
            raise DuplicateDocumentError(
                f"Document déjà importé : {file_path.name} (hash {file_hash})"
            )

        cursor = connection.execute(
            """
            INSERT INTO documents (title, file_path, file_hash, file_type)
            VALUES (?, ?, ?, ?)
            """,
            (
                title or file_path.stem,
                str(file_path),
                file_hash,
                file_type,
            ),
        )
        connection.commit()

        new_document_id = cursor.lastrowid

        if new_document_id is None:
            raise RuntimeError("Insertion du document sans identifiant")

        record_document_event(
            connection,
            new_document_id,
            "importé",
            f"Fichier importé : {file_path.name}",
        )

        row = connection.execute(
            """
            SELECT id, title, file_path, file_hash, file_type, status
            FROM documents
            WHERE id = ?
            """,
            (new_document_id,),
        ).fetchone()

        return ImportedDocument(
            id=row[0],
            title=row[1],
            file_path=Path(row[2]),
            file_hash=row[3],
            file_type=row[4],
            status=row[5],
        )
    finally:
        connection.close()


def list_documents(config=None) -> list[ImportedDocument]:
    connection = connect(config)

    try:
        rows = connection.execute(
            """
            SELECT id, title, file_path, file_hash, file_type, status
            FROM documents
            ORDER BY imported_at DESC
            """
        ).fetchall()

        return [
            ImportedDocument(
                id=row[0],
                title=row[1],
                file_path=Path(row[2]),
                file_hash=row[3],
                file_type=row[4],
                status=row[5],
            )
            for row in rows
        ]
    finally:
        connection.close()

def search_documents(
    query: str | None = None,
    file_type: str | None = None,
    status: str | None = None,
    domain_id: int | None = None,
    imported_after: str | None = None,
    imported_before: str | None = None,
    config=None,
) -> list[ImportedDocument]:
    connection = connect(config)

    try:
        conditions: list[str] = []
        parameters: list[str | int] = []

        if query:
            conditions.append(
                "(LOWER(title) LIKE ? OR LOWER(file_path) LIKE ?)"
            )
            search = f"%{query.lower()}%"
            parameters.extend([search, search])

        if file_type:
            conditions.append("file_type = ?")
            parameters.append(file_type.lower())

        if status:
            conditions.append("status = ?")
            parameters.append(status.lower())

        if imported_after:
            conditions.append("date(imported_at) >= date(?)")
            parameters.append(imported_after)

        if imported_before:
            conditions.append("date(imported_at) <= date(?)")
            parameters.append(imported_before)

        sql = """
            SELECT DISTINCT
                documents.id,
                documents.title,
                documents.file_path,
                documents.file_hash,
                documents.file_type,
                documents.status
            FROM documents
        """

        if domain_id is not None:
            sql += """
                JOIN document_domains
                    ON document_domains.document_id = documents.id
            """
            conditions.append("document_domains.domain_id = ?")
            parameters.append(domain_id)

        if conditions:
            sql += " WHERE " + " AND ".join(conditions)

        sql += " ORDER BY documents.imported_at DESC"

        rows = connection.execute(sql, parameters).fetchall()

        return [
            ImportedDocument(
                id=row[0],
                title=row[1],
                file_path=Path(row[2]),
                file_hash=row[3],
                file_type=row[4],
                status=row[5],
            )
            for row in rows
        ]
    finally:
        connection.close()

@dataclass(frozen=True)
class DocumentMetadata:
    document: ImportedDocument
    domain_ids: list[int]


def get_document_metadata(
    document_id: int,
    config=None,
) -> DocumentMetadata:
    connection = connect(config)

    try:
        row = connection.execute(
            """
            SELECT id, title, file_path, file_hash, file_type, status
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()

        if row is None:
            raise ValueError(f"Document introuvable : {document_id}")

        domain_rows = connection.execute(
            """
            SELECT domain_id
            FROM document_domains
            WHERE document_id = ?
            ORDER BY domain_id ASC
            """,
            (document_id,),
        ).fetchall()

        return DocumentMetadata(
            document=ImportedDocument(
                id=row[0],
                title=row[1],
                file_path=Path(row[2]),
                file_hash=row[3],
                file_type=row[4],
                status=row[5],
            ),
            domain_ids=[domain_row[0] for domain_row in domain_rows],
        )
    finally:
        connection.close()

def ensure_indexing_status_column(connection: sqlite3.Connection) -> None:
    columns = {
        row[1]
        for row in connection.execute(
            "PRAGMA table_info(documents)"
        ).fetchall()
    }

    if "indexing_status" not in columns:
        connection.execute(
            "ALTER TABLE documents ADD COLUMN indexing_status TEXT "
            "NOT NULL DEFAULT 'non indexé'"
        )

    connection.commit()


def get_indexing_status(
    document_id: int,
    config=None,
) -> str:
    connection = connect(config)

    try:
        ensure_indexing_status_column(connection)

        row = connection.execute(
            "SELECT indexing_status FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

        if row is None:
            raise ValueError(f"Document introuvable : {document_id}")

        return row[0]
    finally:
        connection.close()


def update_indexing_status(
    document_id: int,
    indexing_status: str,
    config=None,
    permissions: Permissions | None = None,
) -> str:
    check_permission(permissions or Permissions(), "library:index")

    if indexing_status not in {"non indexé", "en cours", "indexé", "échec"}:
        raise ValueError(f"Statut d'indexation invalide : {indexing_status}")

    connection = connect(config)

    try:
        ensure_indexing_status_column(connection)

        cursor = connection.execute(
            "UPDATE documents SET indexing_status = ? WHERE id = ?",
            (indexing_status, document_id),
        )
        connection.commit()

        if cursor.rowcount != 1:
            raise ValueError(f"Document introuvable : {document_id}")

        return indexing_status
    finally:
        connection.close()

@dataclass(frozen=True)
class ImportBatch:
    imported: list[ImportedDocument]
    skipped: list[Path]


def import_documents(
    file_paths: list[Path],
    config=None,
    permissions: Permissions | None = None,
) -> ImportBatch:
    check_permission(permissions or Permissions(), "library:import")

    imported: list[ImportedDocument] = []
    skipped: list[Path] = []

    for file_path in file_paths:
        try:
            imported.append(
                import_document(
                    Path(file_path),
                    config=config,
                    permissions=permissions,
                )
            )
        except DuplicateDocumentError as error:
            skipped.append(Path(file_path))
            record_import_error(
                file_path,
                "duplicate",
                str(error),
                config=config,
                permissions=permissions,
            )
        except ValueError as error:
            skipped.append(Path(file_path))
            record_import_error(
                file_path,
                "invalid",
                str(error),
                config=config,
                permissions=permissions,
            )

    return ImportBatch(imported=imported, skipped=skipped)


def import_directory(
    directory_path: Path,
    config=None,
    permissions: Permissions | None = None,
) -> ImportBatch:
    check_permission(permissions or Permissions(), "library:import")

    directory = Path(directory_path)

    if not directory.is_dir():
        raise NotADirectoryError(f"Dossier introuvable : {directory}")

    file_paths = sorted(
        path
        for path in directory.iterdir()
        if path.is_file()
    )

    return import_documents(
        file_paths,
        config=config,
        permissions=permissions,
    )
def archive_document(
    document_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> ImportedDocument:
    check_permission(permissions or Permissions(), "library:archive")

    connection = connect(config)

    try:
        cursor = connection.execute(
            """
            UPDATE documents
            SET status = 'archivé'
            WHERE id = ?
            """,
            (document_id,),
        )

        connection.commit()

        if cursor.rowcount != 1:
            raise ValueError(f"Document introuvable : {document_id}")

        record_document_event(
            connection,
            document_id,
            "archivé",
            "Document archivé",
        )

        row = connection.execute(
            """
            SELECT id, title, file_path, file_hash, file_type, status
            FROM documents
            WHERE id = ?
            """,
            (document_id,),
        ).fetchone()

        return ImportedDocument(
            id=row[0],
            title=row[1],
            file_path=Path(row[2]),
            file_hash=row[3],
            file_type=row[4],
            status=row[5],
        )
    finally:
        connection.close()


def delete_document(
    document_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> None:
    check_permission(permissions or Permissions(), "library:delete")

    connection = connect(config)

    try:
        exists = connection.execute(
            "SELECT 1 FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

        if exists is None:
            raise ValueError(f"Document introuvable : {document_id}")

        record_document_event(
            connection,
            document_id,
            "supprimé",
            "Document supprimé",
        )

        connection.execute(
            "DELETE FROM documents WHERE id = ?",
            (document_id,),
        )
        connection.commit()
    finally:
        connection.close()

@dataclass(frozen=True)
class DocumentEvent:
    id: int
    document_id: int
    event_type: str
    detail: str | None
    created_at: str

@dataclass(frozen=True)
class DocumentVersion:
    id: int
    document_id: int
    version_number: int
    file_path: Path
    file_hash: str
    created_at: str


def ensure_document_versions_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS document_versions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            version_number INTEGER NOT NULL,
            file_path TEXT NOT NULL,
            file_hash TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (document_id, version_number)
        )
        """
    )
    connection.commit()


def add_document_version(
    document_id: int,
    file_path: Path,
    config=None,
    permissions: Permissions | None = None,
) -> DocumentVersion:
    check_permission(permissions or Permissions(), "library:import")

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    file_hash = compute_file_hash(file_path)
    connection = connect(config)

    try:
        exists = connection.execute(
            "SELECT 1 FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

        if exists is None:
            raise ValueError(f"Document introuvable : {document_id}")

        ensure_document_versions_table(connection)

        row = connection.execute(
            """
            SELECT COALESCE(MAX(version_number), 0)
            FROM document_versions
            WHERE document_id = ?
            """,
            (document_id,),
        ).fetchone()

        version_number = row[0] + 1

        cursor = connection.execute(
            """
            INSERT INTO document_versions
                (document_id, version_number, file_path, file_hash)
            VALUES (?, ?, ?, ?)
            """,
            (
                document_id,
                version_number,
                str(file_path),
                file_hash,
            ),
        )
        connection.commit()

        record_document_event(
            connection,
            document_id,
            "version ajoutée",
            f"Version {version_number} ajoutée : {file_path.name}",
        )

        created = connection.execute(
            """
            SELECT id, document_id, version_number, file_path, file_hash, created_at
            FROM document_versions
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return DocumentVersion(
            id=created[0],
            document_id=created[1],
            version_number=created[2],
            file_path=Path(created[3]),
            file_hash=created[4],
            created_at=created[5],
        )
    finally:
        connection.close()


def list_document_versions(
    document_id: int,
    config=None,
) -> list[DocumentVersion]:
    connection = connect(config)

    try:
        ensure_document_versions_table(connection)

        rows = connection.execute(
            """
            SELECT id, document_id, version_number, file_path, file_hash, created_at
            FROM document_versions
            WHERE document_id = ?
            ORDER BY version_number ASC
            """,
            (document_id,),
        ).fetchall()

        return [
            DocumentVersion(
                id=row[0],
                document_id=row[1],
                version_number=row[2],
                file_path=Path(row[3]),
                file_hash=row[4],
                created_at=row[5],
            )
            for row in rows
        ]
    finally:
        connection.close()


def ensure_document_history_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS document_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            detail TEXT,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()


def record_document_event(
    connection: sqlite3.Connection,
    document_id: int,
    event_type: str,
    detail: str | None = None,
) -> None:
    ensure_document_history_table(connection)

    connection.execute(
        """
        INSERT INTO document_history (document_id, event_type, detail)
        VALUES (?, ?, ?)
        """,
        (document_id, event_type, detail),
    )
    connection.commit()


def get_document_history(
    document_id: int,
    config=None,
) -> list[DocumentEvent]:
    connection = connect(config)

    try:
        ensure_document_history_table(connection)

        rows = connection.execute(
            """
            SELECT id, document_id, event_type, detail, created_at
            FROM document_history
            WHERE document_id = ?
            ORDER BY created_at ASC, id ASC
            """,
            (document_id,),
        ).fetchall()

        return [
            DocumentEvent(
                id=row[0],
                document_id=row[1],
                event_type=row[2],
                detail=row[3],
                created_at=row[4],
            )
            for row in rows
        ]
    finally:
        connection.close()
