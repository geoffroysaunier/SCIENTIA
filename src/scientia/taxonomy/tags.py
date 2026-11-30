import sqlite3
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class Tag:
    id: int
    name: str
    created_at: str


def ensure_tags_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS tags (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()


def create_tag(
    name: str,
    config=None,
    permissions: Permissions | None = None,
) -> Tag:
    check_permission(permissions or Permissions(), "taxonomy:write")

    name = name.strip()

    if not name:
        raise ValueError("Le nom de l'étiquette ne peut pas être vide")

    connection = connect(config)

    try:
        ensure_tags_table(connection)

        existing = connection.execute(
            "SELECT id FROM tags WHERE name = ?",
            (name,),
        ).fetchone()

        if existing:
            raise ValueError(f"Étiquette déjà existante : {name}")

        cursor = connection.execute(
            "INSERT INTO tags (name) VALUES (?)",
            (name,),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, name, created_at
            FROM tags
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return Tag(
            id=row[0],
            name=row[1],
            created_at=row[2],
        )
    finally:
        connection.close()


def list_tags(config=None) -> list[Tag]:
    connection = connect(config)

    try:
        ensure_tags_table(connection)

        rows = connection.execute(
            """
            SELECT id, name, created_at
            FROM tags
            ORDER BY name ASC
            """
        ).fetchall()

        return [
            Tag(
                id=row[0],
                name=row[1],
                created_at=row[2],
            )
            for row in rows
        ]
    finally:
        connection.close()
