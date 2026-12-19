import re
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


MAX_CONTEXT_CHARS = 3600


def select_passages(
    results: list[ChunkSearchResult],
    config=None,
    max_passages: int = 3,
    max_chars: int = MAX_CONTEXT_CHARS,
    window: int = DEFAULT_WINDOW,
) -> list[tuple[ChunkSearchResult, Passage]]:
    selected: list[tuple[ChunkSearchResult, Passage]] = []
    used_ids: set[int] = set()
    total = 0

    for result in results:
        if len(selected) >= max_passages:
            break

        if is_reference_chunk(result.text):
            continue

        passage = build_passage(result, config=config, window=window)

        if used_ids.intersection(passage.chunk_ids):
            continue

        if selected and total + len(passage.text) > max_chars:
            continue

        selected.append((result, passage))
        used_ids.update(passage.chunk_ids)
        total += len(passage.text)

    return selected


_REFERENCE_MARKERS = re.compile(r"\b\d{1,4}:\d{2,}\b|Phys\. Rev\.|arXiv:")


def is_reference_chunk(text: str) -> bool:
    return len(_REFERENCE_MARKERS.findall(text)) >= 2


GENERATION_PASSAGES = 6
GENERATION_WINDOW = 1
GENERATION_CANDIDATES = 24

RERANKED_PASSAGES = 4
