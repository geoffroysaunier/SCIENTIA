from dataclasses import dataclass

from scientia.core.database import connect
from scientia.search.semantic import ChunkSearchResult

DEFAULT_WINDOW = 1
MIN_OVERLAP = 20


@dataclass(frozen=True)
class Passage:
    text: str
    chunk_ids: list[int]


def _join(first: str, second: str) -> str:
    longest = min(len(first), len(second))

    for size in range(longest, MIN_OVERLAP - 1, -1):
        if first.endswith(second[:size]):
            return first + second[size:]

    return f"{first}\n{second}"


def merge_overlapping(texts: list[str]) -> str:
    merged = ""

    for text in texts:
        merged = _join(merged, text) if merged else text

    return merged


def build_passage(
    result: ChunkSearchResult,
    config=None,
    window: int = DEFAULT_WINDOW,
) -> Passage:
    connection = connect(config)

    try:
        rows = connection.execute(
            """
            SELECT id, text
            FROM document_chunks
            WHERE document_id = ?
              AND chunk_index BETWEEN ? AND ?
              AND embedding_model = (
                  SELECT embedding_model FROM document_chunks WHERE id = ?
              )
            ORDER BY chunk_index
            """,
            (
                result.document_id,
                result.chunk_index - window,
                result.chunk_index + window,
                result.chunk_id,
            ),
        ).fetchall()
    finally:
        connection.close()

    if not rows:
        return Passage(text=result.text, chunk_ids=[result.chunk_id])

    return Passage(
        text=merge_overlapping([row[1] for row in rows]),
        chunk_ids=[row[0] for row in rows],
    )
