import sqlite3
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class Project:
    id: int
    name: str
    created_at: str


@dataclass(frozen=True)
class Note:
    id: int
    project_id: int
    title: str
    content: str
    created_at: str


def ensure_project_tables(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS project_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (project_id) REFERENCES projects(id)
        )
        """
    )
    connection.commit()


def create_project(
    name: str,
    config=None,
    permissions: Permissions | None = None,
) -> Project:
    check_permission(permissions or Permissions(), "projects:write")

    name = name.strip()

    if not name:
        raise ValueError("Le nom du projet ne peut pas être vide")

    connection = connect(config)

    try:
        ensure_project_tables(connection)

        cursor = connection.execute(
            "INSERT INTO projects (name) VALUES (?)",
            (name,),
        )
        connection.commit()

        row = connection.execute(
            "SELECT id, name, created_at FROM projects WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        return Project(
            id=row[0],
            name=row[1],
            created_at=row[2],
        )
    finally:
        connection.close()


def add_note(
    project_id: int,
    title: str,
    content: str,
    config=None,
    permissions: Permissions | None = None,
) -> Note:
    check_permission(permissions or Permissions(), "projects:write")

    title = title.strip()
    content = content.strip()

    if not title:
        raise ValueError("Le titre de la note ne peut pas être vide")

    if not content:
        raise ValueError("Le contenu de la note ne peut pas être vide")

    connection = connect(config)

    try:
        ensure_project_tables(connection)

        project = connection.execute(
            "SELECT id FROM projects WHERE id = ?",
            (project_id,),
        ).fetchone()

        if project is None:
            raise ValueError(f"Projet introuvable : {project_id}")

        cursor = connection.execute(
            """
            INSERT INTO project_notes
                (project_id, title, content)
            VALUES (?, ?, ?)
            """,
            (project_id, title, content),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, project_id, title, content, created_at
            FROM project_notes
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return Note(
            id=row[0],
            project_id=row[1],
            title=row[2],
            content=row[3],
            created_at=row[4],
        )
    finally:
        connection.close()


def list_notes(
    project_id: int,
    config=None,
) -> list[Note]:
    connection = connect(config)

    try:
        ensure_project_tables(connection)

        rows = connection.execute(
            """
            SELECT id, project_id, title, content, created_at
            FROM project_notes
            WHERE project_id = ?
            ORDER BY id ASC
            """,
            (project_id,),
        ).fetchall()

        return [
            Note(
                id=row[0],
                project_id=row[1],
                title=row[2],
                content=row[3],
                created_at=row[4],
            )
            for row in rows
        ]
    finally:
        connection.close()
