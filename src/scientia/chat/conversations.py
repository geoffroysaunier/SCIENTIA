import sqlite3
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class Conversation:
    id: int
    title: str
    created_at: str


@dataclass(frozen=True)
class ChatMessage:
    id: int
    conversation_id: int
    role: str
    content: str
    created_at: str


def ensure_chat_tables(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS chat_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id)
        )
        """
    )
    connection.commit()


def create_conversation(
    title: str,
    config=None,
    permissions: Permissions | None = None,
) -> Conversation:
    check_permission(permissions or Permissions(), "chat:write")

    title = title.strip()

    if not title:
        raise ValueError("Le titre de conversation ne peut pas être vide")

    connection = connect(config)

    try:
        ensure_chat_tables(connection)

        cursor = connection.execute(
            "INSERT INTO conversations (title) VALUES (?)",
            (title,),
        )
        connection.commit()

        row = connection.execute(
            "SELECT id, title, created_at FROM conversations WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()

        return Conversation(
            id=row[0],
            title=row[1],
            created_at=row[2],
        )
    finally:
        connection.close()


def add_chat_message(
    conversation_id: int,
    role: str,
    content: str,
    config=None,
    permissions: Permissions | None = None,
) -> ChatMessage:
    check_permission(permissions or Permissions(), "chat:write")

    if role not in {"utilisateur", "assistant"}:
        raise ValueError(f"Rôle de message invalide : {role}")

    content = content.strip()

    if not content:
        raise ValueError("Le contenu du message ne peut pas être vide")

    connection = connect(config)

    try:
        ensure_chat_tables(connection)

        conversation = connection.execute(
            "SELECT id FROM conversations WHERE id = ?",
            (conversation_id,),
        ).fetchone()

        if conversation is None:
            raise ValueError(
                f"Conversation introuvable : {conversation_id}"
            )

        cursor = connection.execute(
            """
            INSERT INTO chat_messages
                (conversation_id, role, content)
            VALUES (?, ?, ?)
            """,
            (conversation_id, role, content),
        )
        connection.commit()

        row = connection.execute(
            """
            SELECT id, conversation_id, role, content, created_at
            FROM chat_messages
            WHERE id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()

        return ChatMessage(
            id=row[0],
            conversation_id=row[1],
            role=row[2],
            content=row[3],
            created_at=row[4],
        )
    finally:
        connection.close()


def list_chat_messages(
    conversation_id: int,
    config=None,
) -> list[ChatMessage]:
    connection = connect(config)

    try:
        ensure_chat_tables(connection)

        rows = connection.execute(
            """
            SELECT id, conversation_id, role, content, created_at
            FROM chat_messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,),
        ).fetchall()

        return [
            ChatMessage(
                id=row[0],
                conversation_id=row[1],
                role=row[2],
                content=row[3],
                created_at=row[4],
            )
            for row in rows
        ]
    finally:
        connection.close()

def list_conversations(
    config=None,
    permissions: Permissions | None = None,
) -> list[Conversation]:
    check_permission(permissions or Permissions(), "chat:read")

    connection = connect(config)

    try:
        ensure_chat_tables(connection)

        rows = connection.execute(
            """
            SELECT id, title, created_at
            FROM conversations
            ORDER BY id DESC
            """
        ).fetchall()

        return [
            Conversation(
                id=row[0],
                title=row[1],
                created_at=row[2],
            )
            for row in rows
        ]
    finally:
        connection.close()

def delete_conversation(
    conversation_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> None:
    check_permission(permissions or Permissions(), "chat:delete")

    connection = connect(config)

    try:
        ensure_chat_tables(connection)

        conversation = connection.execute(
            "SELECT id FROM conversations WHERE id = ?",
            (conversation_id,),
        ).fetchone()

        if conversation is None:
            raise ValueError(
                f"Conversation introuvable : {conversation_id}"
            )

        connection.execute(
            """
            DELETE FROM chat_messages
            WHERE conversation_id = ?
            """,
            (conversation_id,),
        )

        connection.execute(
            """
            DELETE FROM conversations
            WHERE id = ?
            """,
            (conversation_id,),
        )

        connection.commit()
    finally:
        connection.close()
