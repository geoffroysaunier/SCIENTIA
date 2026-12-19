from scientia.core.database import connect
from scientia.search.semantic import ChunkSearchResult

DEFAULT_WINDOW = 1
MIN_OVERLAP = 20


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
) -> str:
    connection = connect(config)

    try:
        rows = connection.execute(
            """
            SELECT text
            FROM document_chunks
            WHERE document_id = ?
              AND chunk_index BETWEEN ? AND ?
            ORDER BY chunk_index
            """,
            (
                result.document_id,
                result.chunk_index - window,
                result.chunk_index + window,
            ),
        ).fetchall()
    finally:
        connection.close()

    if not rows:
        return result.text

    return merge_overlapping([row[0] for row in rows])
