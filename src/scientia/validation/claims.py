import sqlite3
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class Claim:
    id: int
    document_id: int
    claim: str
    status: str
    created_at: str


def ensure_claims_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS scientific_claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            claim TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'non_verifie',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (document_id) REFERENCES documents(id)
        )
        """
    )
    connection.commit()


def flag_unverified_claim(
    document_id: int,
    claim: str,
    config=None,
    permissions: Permissions | None = None,
) -> Claim:
    check_permission(permissions or Permissions(), "validation:write")

    claim = claim.strip()

    if not claim:
        raise ValueError("L'affirmation ne peut pas être vide")

    connection = connect(config)

    try:
        ensure_claims_table(connection)

        document = connection.execute(
            "SELECT id FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

        if document is None:
            raise ValueError(f"Document introuvable : {document_id}")

        cursor = connection.execute(
            """
            INSERT INTO scientific_claims
                (document_id, claim)
            VALUES (?, ?)
            """,
            (document_id, claim),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, document_id, claim, status, created_at
            FROM scientific_claims
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return Claim(
            id=row[0],
            document_id=row[1],
            claim=row[2],
            status=row[3],
            created_at=row[4],
        )
    finally:
        connection.close()


def list_claims(
    config=None,
    status: str | None = None,
) -> list[Claim]:
    connection = connect(config)

    try:
        ensure_claims_table(connection)

        if status is None:
            rows = connection.execute(
                """
                SELECT id, document_id, claim, status, created_at
                FROM scientific_claims
                ORDER BY id ASC
                """
            ).fetchall()
        else:
            rows = connection.execute(
                """
                SELECT id, document_id, claim, status, created_at
                FROM scientific_claims
                WHERE status = ?
                ORDER BY id ASC
                """,
                (status,),
            ).fetchall()

        return [
            Claim(
                id=row[0],
                document_id=row[1],
                claim=row[2],
                status=row[3],
                created_at=row[4],
            )
            for row in rows
        ]
    finally:
        connection.close()
