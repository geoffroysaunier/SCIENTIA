import json
import sys
from pathlib import Path

from scientia.chat.answers import (
    GENERATION_CANDIDATES,
    GENERATION_WINDOW,
    RERANKED_PASSAGES,
    _rerank,
)
from scientia.chat.context import select_passages
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.rerank import get_reranker
from scientia.search.semantic import search_chunks

LIMIT = 3
WIDTH = 900


def resolve(argument: str) -> str:
    if argument.isdigit():
        cases = json.loads(Path("eval/generation.json").read_text(encoding="utf-8"))

        return cases[int(argument) - 1]["question"]

    return argument


def main(argument: str) -> None:
    question = resolve(argument)
    config = default_config()
    permissions = create_permissions("ingest:search", "ingest:embed")
    results = search_chunks(
        question,
        config=config,
        permissions=permissions,
        limit=max(LIMIT * 4, GENERATION_CANDIDATES),
    )
    results = _rerank(question, results, get_reranker(config))
    selected = select_passages(
        results,
        config=config,
        max_passages=max(LIMIT, RERANKED_PASSAGES),
        window=GENERATION_WINDOW,
    )

    print(question)

    for number, (_, passage) in enumerate(selected, 1):
        print(f"--- passage {number} ({len(passage.text)} caractères)")
        print(passage.text[:WIDTH].replace("\n", " "))


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]))
