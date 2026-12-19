from pathlib import Path

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission
from scientia.ingest.extract import extract_pdf_text
from scientia.ingest.indexing import index_document_text


def process_queue_item(
    item_id: int,
    config=None,
    permissions: Permissions | None = None,
):
    check_permission(permissions or Permissions(), "ingest:process")

    return _extract_and_index(item_id, config, permissions, required_status=None)


def reindex_queue_item(
    item_id: int,
    config=None,
    permissions: Permissions | None = None,
):
    check_permission(permissions or Permissions(), "ingest:process")

    return _extract_and_index(item_id, config, permissions, required_status="indexé")


def _extract_and_index(
    item_id: int,
    config,
    permissions: Permissions | None,
    required_status: str | None,
):
    connection = connect(config)

    try:
        queue_row = connection.execute(
            """
            SELECT id, document_id, status, created_at
            FROM ingestion_queue
            WHERE id = ?
            """,
            (item_id,),
        ).fetchone()

        if queue_row is None:
            raise ValueError(f"Élément de file introuvable : {item_id}")

        if required_status is not None and queue_row[2] != required_status:
            raise ValueError(
                f"Élément non {required_status} : {queue_row[2]}"
            )

        document_row = connection.execute(
            """
            SELECT id, file_path, file_type
            FROM documents
            WHERE id = ?
            """,
            (queue_row[1],),
        ).fetchone()

        if document_row is None:
            raise ValueError(
                f"Document introuvable : {queue_row[1]}"
            )

        file_path = Path(document_row[1])

        if document_row[2] != "pdf":
            raise ValueError(
                f"Le document n’est pas un PDF : {file_path.name}"
            )

        extracted = extract_pdf_text(
            file_path,
            permissions=permissions,
        )

        chunks = index_document_text(
            document_row[0],
            extracted.text,
            config=config,
            permissions=permissions,
        )

        connection.execute(
            """
            UPDATE ingestion_queue
            SET status = ?
            WHERE id = ?
            """,
            ("indexé", item_id),
        )
        connection.commit()

        return {
            "item_id": item_id,
            "document_id": document_row[0],
            "chunk_count": len(chunks),
            "status": "indexé",
        }
    finally:
        connection.close()
