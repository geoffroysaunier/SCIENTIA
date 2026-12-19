import re
import sqlite3

HYBRID_CANDIDATES = 50
RRF_K = 60
MIN_TOKEN_LENGTH = 4
_TOKEN = re.compile(r"\w+", re.UNICODE)

_SQL = """
    SELECT document_chunks.id
    FROM chunks_fts
    JOIN document_chunks ON document_chunks.id = chunks_fts.rowid
    WHERE chunks_fts MATCH ?
      AND document_chunks.embedding_model = ?
    ORDER BY bm25(chunks_fts)
    LIMIT ?
"""


def build_match_query(query: str) -> str | None:
    tokens: list[str] = []

    for token in _TOKEN.findall(query.lower()):
        if len(token) >= MIN_TOKEN_LENGTH and token not in tokens:
            tokens.append(token)

    if not tokens:
        return None

    return " OR ".join(f'"{token}"' for token in tokens)


def lexical_rank(
    connection: sqlite3.Connection,
    query: str,
    model_name: str,
    limit: int = HYBRID_CANDIDATES,
) -> list[int]:
    match = build_match_query(query)

    if match is None:
        return []

    try:
        rows = connection.execute(_SQL, (match, model_name, limit)).fetchall()
    except sqlite3.OperationalError:
        return []

    return [row[0] for row in rows]


def fuse_rankings(
    rankings: list[list[int]],
    k: int = RRF_K,
    weights: list[float] | None = None,
) -> dict[int, float]:
    scores: dict[int, float] = {}

    for position, ranking in enumerate(rankings):
        weight = 1.0 if weights is None else weights[position]

        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + weight / (k + rank)

    return scores
