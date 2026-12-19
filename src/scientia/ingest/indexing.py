import json
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission
from scientia.ingest.chunking import chunk_text
from scientia.ingest.embeddings import embed_texts, get_backend

# Estimation empirique : MiniLM lit 128 jetons pour environ 350 caractères.
CHARS_PER_TOKEN = 2.75
MAX_CHUNK_CHARS = 1500
MIN_CHUNK_CHARS = 50


def chunk_settings(max_tokens: int) -> tuple[int, int]:
    if max_tokens <= 0:
        raise ValueError("Le nombre maximal de jetons doit être strictement positif")

    size = int(max_tokens * CHARS_PER_TOKEN) // 10 * 10
    size = max(MIN_CHUNK_CHARS, min(size, MAX_CHUNK_CHARS))

    return size, size // 5


@dataclass(frozen=True)
class IndexedChunk:
    id: int
    document_id: int
    chunk_index: int
    text: str
    embedding: list[float]


def index_document_text(
    document_id: int,
    text: str,
    config=None,
    permissions: Permissions | None = None,
) -> list[IndexedChunk]:
    check_permission(permissions or Permissions(), "ingest:index")

    connection = connect(config)

    try:
        document = connection.execute(
            "SELECT id FROM documents WHERE id = ?",
            (document_id,),
        ).fetchone()

        if document is None:
            raise ValueError(f"Document introuvable : {document_id}")

        backend = get_backend(config)
        chunk_size, overlap = chunk_settings(backend.max_tokens)
        chunks = chunk_text(text, chunk_size=chunk_size, overlap=overlap)
        embeddings = (
            embed_texts(
                [chunk.text for chunk in chunks],
                permissions=permissions,
                config=config,
            )
            if chunks
            else []
        )
        model_name = backend.name

        connection.execute(
            "DELETE FROM document_chunks WHERE document_id = ? AND embedding_model = ?",
            (document_id, model_name),
        )

        indexed: list[IndexedChunk] = []

        for chunk, embedding in zip(chunks, embeddings, strict=True):
            cursor = connection.execute(
                """
                INSERT INTO document_chunks
                    (document_id, chunk_index, text, embedding, embedding_model)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    document_id,
                    chunk.index,
                    chunk.text,
                    json.dumps(embedding),
                    model_name,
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
    model: str | None = None,
) -> list[IndexedChunk]:
    model_name = model or get_backend(config).name
    connection = connect(config)

    try:
        rows = connection.execute(
            """
            SELECT id, document_id, chunk_index, text, embedding
            FROM document_chunks
            WHERE document_id = ?
              AND embedding_model = ?
            ORDER BY chunk_index ASC
            """,
            (document_id, model_name),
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
