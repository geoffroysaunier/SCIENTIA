import sqlite3
from dataclasses import dataclass

from scientia.library.documents import record_document_event

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class QueueItem:
    id: int
    document_id: int
    status: str
    created_at: str


def ensure_queue_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS ingestion_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL UNIQUE,
            status TEXT NOT NULL DEFAULT 'en_attente',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        )
        """
    )
    connection.commit()


def add_document_to_queue(
    document_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> QueueItem:
    check_permission(permissions or Permissions(), "ingest:write")

    connection = connect(config)

    try:
        ensure_queue_table(connection)

        document = connection.execute(
            "SELECT id FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

        if document is None:
            raise ValueError(f"Document introuvable : {document_id}")

        existing = connection.execute(
            "SELECT id FROM ingestion_queue WHERE document_id = ?",
            (document_id,),
        ).fetchone()

        if existing:
            raise ValueError(
                f"Document déjà présent dans la salle d'attente : {document_id}"
            )

        cursor = connection.execute(
            "INSERT INTO ingestion_queue (document_id) VALUES (?)",
            (document_id,),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, document_id, status, created_at
            FROM ingestion_queue
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return QueueItem(
            id=row[0],
            document_id=row[1],
            status=row[2],
            created_at=row[3],
        )
    finally:
        connection.close()


def list_queue(
    config=None,
    status: str | None = None,
) -> list[QueueItem]:
    connection = connect(config)

    try:
        ensure_queue_table(connection)

        if status is None:
            rows = connection.execute(
                """
                SELECT id, document_id, status, created_at
                FROM ingestion_queue
                ORDER BY created_at ASC, id ASC
                """
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT id, document_id, status, created_at
                FROM ingestion_queue
                WHERE status = ?
                ORDER BY created_at ASC, id ASC
                """,
                (status,),
            ).fetchall()

        return [
            QueueItem(
                id=row[0],
                document_id=row[1],
                status=row[2],
                created_at=row[3],
            )
            for row in rows
        ]
    finally:
        connection.close()


def validate_queue_item(
    item_id: int,
    decision: str,
    config=None,
    permissions: Permissions | None = None,
) -> QueueItem:
    check_permission(permissions or Permissions(), "ingest:validate")

    if decision not in {"validé", "rejeté"}:
        raise ValueError(f"Décision de validation invalide : {decision}")

    connection = connect(config)

    try:
        ensure_queue_table(connection)

        cursor = connection.execute(
            """
            UPDATE ingestion_queue
            SET status = ?
            WHERE id = ?
            """,
            (decision, item_id),
        )
        connection.commit()

        if cursor.rowcount != 1:
            raise ValueError(f"Élément de file introuvable : {item_id}")

        row = connection.execute(
            """
            SELECT id, document_id, status, created_at
            FROM ingestion_queue
            WHERE id = ?
            """,
            (item_id,),
        ).fetchone()

        record_document_event(
            connection,
            row[1],
            f"ingestion {decision}",
            f"Document {decision} dans la salle d'attente",
        )

        return QueueItem(
            id=row[0],
            document_id=row[1],
            status=row[2],
            created_at=row[3],
        )
    finally:
        connection.close()

def remove_queue_item(
    item_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> QueueItem:
    check_permission(permissions or Permissions(), "ingest:write")

    connection = connect(config)

    try:
        ensure_queue_table(connection)

        row = connection.execute(
            """
            SELECT id, document_id, status, created_at
            FROM ingestion_queue
            WHERE id = ?
            """,
            (item_id,),
        ).fetchone()

        if row is None:
            raise ValueError(f"Élément de file introuvable : {item_id}")

        connection.execute(
            "DELETE FROM ingestion_queue WHERE id = ?",
            (item_id,),
        )
        connection.commit()

        return QueueItem(
            id=row[0],
            document_id=row[1],
            status=row[2],
            created_at=row[3],
        )
    finally:
        connection.close()
