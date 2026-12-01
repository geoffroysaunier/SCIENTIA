import json
import math
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission
from scientia.ingest.embeddings import embed_text
from scientia.ingest.indexing import ensure_chunks_table


@dataclass(frozen=True)
class ChunkSearchResult:
    chunk_id: int
    document_id: int
    chunk_index: int
    text: str
    score: float


def _cosine_similarity(
    first: list[float],
    second: list[float],
) -> float:
    first_norm = math.sqrt(sum(value * value for value in first))
    second_norm = math.sqrt(sum(value * value for value in second))

    if first_norm == 0 or second_norm == 0:
        return 0.0

    dot_product = sum(
        first_value * second_value
        for first_value, second_value in zip(first, second)
    )

    return dot_product / (first_norm * second_norm)


def search_chunks(
    query: str,
    config=None,
    permissions: Permissions | None = None,
    limit: int = 5,
) -> list[ChunkSearchResult]:
    check_permission(permissions or Permissions(), "ingest:search")

    if not query.strip():
        raise ValueError("La requête de recherche ne peut pas être vide")

    if limit <= 0:
        raise ValueError("La limite doit être strictement positive")

    query_embedding = embed_text(
        query,
        permissions=permissions,
    )

    connection = connect(config)

    try:
        ensure_chunks_table(connection)

        rows = connection.execute(
            """
            SELECT id, document_id, chunk_index, text, embedding
            FROM document_chunks
            """
        ).fetchall()

        results: list[ChunkSearchResult] = []

        for row in rows:
            embedding = json.loads(row[4])
            score = _cosine_similarity(query_embedding, embedding)

            results.append(
                ChunkSearchResult(
                    chunk_id=row[0],
                    document_id=row[1],
                    chunk_index=row[2],
                    text=row[3],
                    score=score,
                )
            )

        results.sort(
            key=lambda result: result.score,
            reverse=True,
        )

        return results[:limit]
    finally:
        connection.close()
