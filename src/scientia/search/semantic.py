import json
import math
from dataclasses import dataclass

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission
from scientia.ingest.embeddings import embed_text, get_backend
from scientia.ingest.reindex import reindex_stale_documents
from scientia.search.lexical import HYBRID_CANDIDATES, fuse_rankings, lexical_rank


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
    hybrid: bool = True,
    lexical_weight: float = 1.0,
) -> list[ChunkSearchResult]:
    check_permission(permissions or Permissions(), "ingest:search")

    if not query.strip():
        raise ValueError("La requête de recherche ne peut pas être vide")

    if limit <= 0:
        raise ValueError("La limite doit être strictement positive")

    reindex_stale_documents(config=config, permissions=permissions)

    query_embedding = embed_text(
        query,
        permissions=permissions,
        config=config,
    )
    model_name = get_backend(config).name

    connection = connect(config)

    try:
        rows = connection.execute(
            """
            SELECT id, document_id, chunk_index, text, embedding
            FROM document_chunks
            WHERE embedding_model = ?
            """,
            (model_name,),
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

        results.sort(key=lambda result: result.score, reverse=True)

        lexical_ids = (
            lexical_rank(connection, query, model_name, HYBRID_CANDIDATES) if hybrid else []
        )

        if lexical_ids:
            fused = fuse_rankings(
                [[item.chunk_id for item in results[:HYBRID_CANDIDATES]], lexical_ids],
                weights=[1.0, lexical_weight],
            )
            results = sorted(
                (item for item in results if item.chunk_id in fused),
                key=lambda item: fused[item.chunk_id],
                reverse=True,
            )

        return results[:limit]
    finally:
        connection.close()
