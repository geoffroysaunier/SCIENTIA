import json
import sqlite3
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission
from scientia.ingest.chunking import chunk_text
from scientia.ingest.embeddings import embed_text


@dataclass(frozen=True)
class IndexedChunk:
    id: int
    document_id: int
    chunk_index: int
    text: str
    embedding: list[float]


def ensure_chunks_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS document_chunks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id INTEGER NOT NULL,
            chunk_index INTEGER NOT NULL,
            text TEXT NOT NULL,
            embedding TEXT NOT NULL,
            UNIQUE (document_id, chunk_index),
            FOREIGN KEY (document_id) REFERENCES documents(id)
        )
        """
    )
    connection.commit()


def index_document_text(
    document_id: int,
    text: str,
    config=None,
    permissions: Permissions | None = None,
) -> list[IndexedChunk]:
    check_permission(permissions or Permissions(), "ingest:index")

    connection = connect(config)

    try:
        ensure_chunks_table(connection)

        document = connection.execute(
            "SELECT id FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

        if document is None:
            raise ValueError(f"Document introuvable : {document_id}")

        connection.execute(
            "DELETE FROM document_chunks WHERE document_id = ?",
            (document_id,),
        )

        chunks = chunk_text(text)
        indexed: list[IndexedChunk] = []

        for chunk in chunks:
            embedding = embed_text(
                chunk.text,
                permissions=permissions,
            )

            cursor = connection.execute(
                """
                INSERT INTO document_chunks
                    (document_id, chunk_index, text, embedding)
                VALUES (?, ?, ?, ?)
                """,
                (
                    document_id,
                    chunk.index,
                    chunk.text,
                    json.dumps(embedding),
                ),
            )

            chunk_id = cursor.lastrowid

            if chunk_id is None:
                raise RuntimeError("Insertion du chunk sans identifiant")

            indexed.append(
                IndexedChunk(
                    id=chunk_id,
                    document_id=document_id,
                    chunk_index=chunk.index,
                    text=chunk.text,
                    embedding=embedding,
                )
            )

        connection.commit()
        return indexed
    finally:
        connection.close()


def list_document_chunks(
    document_id: int,
    config=None,
) -> list[IndexedChunk]:
    connection = connect(config)

    try:
        ensure_chunks_table(connection)

        rows = connection.execute(
            """
            SELECT id, document_id, chunk_index, text, embedding
            FROM document_chunks
            WHERE document_id = ?
            ORDER BY chunk_index ASC
            """,
            (document_id,),
        ).fetchall()

        return [
            IndexedChunk(
                id=row[0],
                document_id=row[1],
                chunk_index=row[2],
                text=row[3],
                embedding=json.loads(row[4]),
            )
            for row in rows
        ]
    finally:
        connection.close()
