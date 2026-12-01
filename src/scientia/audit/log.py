import sqlite3
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class AuditEvent:
    id: int
    action: str
    subject: str
    created_at: str


def ensure_audit_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS audit_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT NOT NULL,
            subject TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()


def record_audit_event(
    action: str,
    subject: str,
    config=None,
    permissions: Permissions | None = None,
) -> AuditEvent:
    check_permission(permissions or Permissions(), "audit:write")

    action = action.strip()
    subject = subject.strip()

    if not action:
        raise ValueError("L’action d’audit ne peut pas être vide")

    if not subject:
        raise ValueError("Le sujet d’audit ne peut pas être vide")

    connection = connect(config)

    try:
        ensure_audit_table(connection)

        cursor = connection.execute(
            "INSERT INTO audit_events (action, subject) VALUES (?, ?)",
            (action, subject),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, action, subject, created_at
            FROM audit_events
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return AuditEvent(
            id=row[0],
            action=row[1],
            subject=row[2],
            created_at=row[3],
        )
    finally:
        connection.close()


def list_audit_events(config=None) -> list[AuditEvent]:
    connection = connect(config)

    try:
        ensure_audit_table(connection)

        rows = connection.execute(
            """
            SELECT id, action, subject, created_at
            FROM audit_events
            ORDER BY id ASC
            """
        ).fetchall()

        return [
            AuditEvent(
                id=row[0],
                action=row[1],
                subject=row[2],
                created_at=row[3],
            )
            for row in rows
        ]
    finally:
        connection.close()
