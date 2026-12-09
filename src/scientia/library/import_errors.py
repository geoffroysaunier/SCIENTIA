import sqlite3
from dataclasses import dataclass
from pathlib import Path

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class ImportErrorRecord:
    id: int
    file_path: str
    error_type: str
    message: str
    created_at: str


def ensure_import_errors_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS import_errors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_path TEXT NOT NULL,
            error_type TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()


def record_import_error(
    file_path: str | Path,
    error_type: str,
    message: str,
    config=None,
    permissions: Permissions | None = None,
) -> ImportErrorRecord:
    check_permission(permissions or Permissions(), "library:import")

    connection = connect(config)

    try:
        ensure_import_errors_table(connection)

        cursor = connection.execute(
            """
            INSERT INTO import_errors (file_path, error_type, message)
            VALUES (?, ?, ?)
            """,
            (str(file_path), error_type, message),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, file_path, error_type, message, created_at
            FROM import_errors
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return ImportErrorRecord(
            id=row[0],
            file_path=row[1],
            error_type=row[2],
            message=row[3],
            created_at=row[4],
        )
    finally:
        connection.close()


def list_import_errors(config=None) -> list[ImportErrorRecord]:
    connection = connect(config)

    try:
        ensure_import_errors_table(connection)

        rows = connection.execute(
            """
            SELECT id, file_path, error_type, message, created_at
            FROM import_errors
            ORDER BY created_at DESC, id DESC
            """
        ).fetchall()

        return [
            ImportErrorRecord(
                id=row[0],
                file_path=row[1],
                error_type=row[2],
                message=row[3],
                created_at=row[4],
            )
            for row in rows
        ]
    finally:
        connection.close()
