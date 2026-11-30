import sqlite3
from dataclasses import dataclass
from pathlib import Path

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class Domain:
    id: int
    name: str
    parent_id: int | None
    created_at: str


def ensure_domains_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS domains (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            parent_id INTEGER,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (parent_id) REFERENCES domains(id)
        )
        """
    )

    columns = {
        row[1]
        for row in connection.execute("PRAGMA table_info(domains)").fetchall()
    }

    if "created_at" not in columns:
        connection.execute(
            "ALTER TABLE domains ADD COLUMN created_at TEXT NOT NULL DEFAULT ''"
        )

    connection.commit()

def create_domain(
    name: str,
    parent_id: int | None = None,
    config=None,
    permissions: Permissions | None = None,
) -> Domain:
    check_permission(permissions or Permissions(), "taxonomy:write")

    name = name.strip()

    if not name:
        raise ValueError("Le nom du domaine ne peut pas être vide")

    if parent_id is not None:
        connection = connect(config)

        try:
            ensure_domains_table(connection)

            parent = connection.execute(
                "SELECT id FROM domains WHERE id = ?",
                (parent_id,),
            ).fetchone()

            if parent is None:
                raise ValueError(f"Domaine parent introuvable : {parent_id}")
        finally:
            connection.close()

    connection = connect(config)

    try:
        ensure_domains_table(connection)

        existing = connection.execute(
            "SELECT id FROM domains WHERE name = ?",
            (name,),
        ).fetchone()

        if existing:
            raise ValueError(f"Domaine déjà existant : {name}")

        cursor = connection.execute(
            """
            INSERT INTO domains (name, parent_id)
            VALUES (?, ?)
            """,
            (name, parent_id),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, name, parent_id, created_at
            FROM domains
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return Domain(
            id=row[0],
            name=row[1],
            parent_id=row[2],
            created_at=row[3],
        )
    finally:
        connection.close()


def list_domains(config=None) -> list[Domain]:
    connection = connect(config)

    try:
        ensure_domains_table(connection)

        rows = connection.execute(
            """
            SELECT id, name, parent_id, created_at
            FROM domains
            ORDER BY name ASC
            """
        ).fetchall()

        return [
            Domain(
                id=row[0],
                name=row[1],
                parent_id=row[2],
                created_at=row[3],
            )
            for row in rows
        ]
    finally:
        connection.close()

@dataclass(frozen=True)
class DocumentDomain:
    document_id: int
    domain_id: int


def ensure_document_domains_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS document_domains (
            document_id INTEGER NOT NULL,
            domain_id INTEGER NOT NULL,
            PRIMARY KEY (document_id, domain_id),
            FOREIGN KEY (document_id) REFERENCES documents(id),
            FOREIGN KEY (domain_id) REFERENCES domains(id)
        )
        """
    )
    connection.commit()


def assign_document_to_domains(
    document_id: int,
    domain_ids: list[int],
    config=None,
    permissions: Permissions | None = None,
) -> list[DocumentDomain]:
    check_permission(permissions or Permissions(), "taxonomy:write")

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

        rows = connection.execute(
            """
            SELECT document_id, domain_id
            FROM document_domains
            WHERE document_id = ?
            ORDER BY domain_id ASC
            """,
            (document_id,),
        ).fetchall()

        return [
            DocumentDomain(
                document_id=row[0],
                domain_id=row[1],
            )
            for row in rows
        ]
    finally:
        connection.close()


def list_document_domains(
    document_id: int,
    config=None,
) -> list[DocumentDomain]:
    connection = connect(config)

    try:
        ensure_domains_table(connection)
        ensure_document_domains_table(connection)

        rows = connection.execute(
            """
            SELECT document_id, domain_id
            FROM document_domains
            WHERE document_id = ?
            ORDER BY domain_id ASC
            """,
            (document_id,),
        ).fetchall()

        return [
            DocumentDomain(
                document_id=row[0],
                domain_id=row[1],
            )
            for row in rows
        ]
    finally:
        connection.close()
