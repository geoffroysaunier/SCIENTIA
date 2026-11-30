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

def rename_domain(
    domain_id: int,
    new_name: str,
    config=None,
    permissions: Permissions | None = None,
) -> Domain:
    check_permission(permissions or Permissions(), "taxonomy:write")

    new_name = new_name.strip()

    if not new_name:
        raise ValueError("Le nouveau nom du domaine ne peut pas être vide")

    connection = connect(config)

    try:
        ensure_domains_table(connection)

        existing = connection.execute(
            "SELECT id FROM domains WHERE name = ? AND id != ?",
            (new_name, domain_id),
        ).fetchone()

        if existing:
            raise ValueError(f"Domaine déjà existant : {new_name}")

        cursor = connection.execute(
            "UPDATE domains SET name = ? WHERE id = ?",
            (new_name, domain_id),
        )
        connection.commit()

        if cursor.rowcount != 1:
            raise ValueError(f"Domaine introuvable : {domain_id}")

        row = connection.execute(
            """
            SELECT id, name, parent_id, created_at
            FROM domains
            WHERE id = ?
            """,
            (domain_id,),
        ).fetchone()

        return Domain(
            id=row[0],
            name=row[1],
            parent_id=row[2],
            created_at=row[3],
        )
    finally:
        connection.close()


def delete_domain(
    domain_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> None:
    check_permission(permissions or Permissions(), "taxonomy:write")

    connection = connect(config)

    try:
        ensure_domains_table(connection)
        ensure_document_domains_table(connection)

        children = connection.execute(
            "SELECT id FROM domains WHERE parent_id = ?",
            (domain_id,),
        ).fetchall()

        if children:
            raise ValueError(
                f"Impossible de supprimer un domaine contenant des sous-domaines : {domain_id}"
            )

        assignments = connection.execute(
            "SELECT document_id FROM document_domains WHERE domain_id = ?",
            (domain_id,),
        ).fetchall()

        if assignments:
            raise ValueError(
                f"Impossible de supprimer un domaine assigné à des documents : {domain_id}"
            )

        cursor = connection.execute(
            "DELETE FROM domains WHERE id = ?",
            (domain_id,),
        )
        connection.commit()

        if cursor.rowcount != 1:
            raise ValueError(f"Domaine introuvable : {domain_id}")
    finally:
        connection.close()

def merge_domains(
    source_id: int,
    target_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> Domain:
    check_permission(permissions or Permissions(), "taxonomy:write")

    if source_id == target_id:
        raise ValueError(
            "Impossible de fusionner un domaine avec lui-même"
        )

    connection = connect(config)

    try:
        ensure_domains_table(connection)
        ensure_document_domains_table(connection)

        source = connection.execute(
            "SELECT id FROM domains WHERE id = ?",
            (source_id,),
        ).fetchone()

        target = connection.execute(
            "SELECT id FROM domains WHERE id = ?",
            (target_id,),
        ).fetchone()

        if source is None:
            raise ValueError(f"Domaine source introuvable : {source_id}")

        if target is None:
            raise ValueError(f"Domaine cible introuvable : {target_id}")

        connection.execute(
            "UPDATE domains SET parent_id = ? WHERE parent_id = ?",
            (target_id, source_id),
        )

        connection.execute(
            """
            INSERT OR IGNORE INTO document_domains (document_id, domain_id)
            SELECT document_id, ? 
            FROM document_domains
            WHERE domain_id = ?
            """,
            (target_id, source_id),
        )

        connection.execute(
            "DELETE FROM document_domains WHERE domain_id = ?",
            (source_id,),
        )

        connection.execute(
            "DELETE FROM domains WHERE id = ?",
            (source_id,),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, name, parent_id, created_at
            FROM domains
            WHERE id = ?
            """,
            (target_id,),
        ).fetchone()

        return Domain(
            id=row[0],
            name=row[1],
            parent_id=row[2],
            created_at=row[3],
        )
    finally:
        connection.close()
