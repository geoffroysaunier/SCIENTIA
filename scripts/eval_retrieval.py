import json
import re
import sys
from pathlib import Path

from scientia.chat.context import is_reference_chunk, select_passages
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.semantic import search_chunks

WEIGHTS = (0.25, 0.5, 0.75, 1.0)
CONTEXT_PASSAGES = 3


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text).lower()


def first_hit(results, expected: list[str]) -> int | None:
    targets = [normalize(item) for item in expected]

    for rank, result in enumerate(results, start=1):
        if is_reference_chunk(result.text):
            continue

        text = normalize(result.text)

        if any(target in text for target in targets):
            return rank

    return None


def in_context(results, expected: list[str], config) -> bool:
    targets = [normalize(item) for item in expected]
    selected = select_passages(results, config=config, max_passages=CONTEXT_PASSAGES)

    return any(
        target in normalize(passage.text)
        for _, passage in selected
        for target in targets
    )


def main(path: str = "eval/retrieval.json", depth: int = 12) -> None:
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    config = default_config()
    permissions = create_permissions("ingest:search", "ingest:embed")

    modes = [("vectoriel", False, 1.0)]
    modes += [(f"hybride w={weight}", True, weight) for weight in WEIGHTS]

    for label, hybrid, weight in modes:
        ranks = []
        context_hits = []

        for case in cases:
            results = search_chunks(
                case["question"],
                config=config,
                permissions=permissions,
                limit=depth,
                hybrid=hybrid,
                lexical_weight=weight,
            )
            ranks.append(first_hit(results[:10], case["expected"]))
            context_hits.append(in_context(results, case["expected"], config))

        found = [rank for rank in ranks if rank is not None]
        total = len(ranks)
        at1 = sum(1 for rank in found if rank <= 1) / total
        at5 = sum(1 for rank in found if rank <= 5) / total
        at10 = len(found) / total
        mrr = sum(1 / rank for rank in found) / total
        context = sum(context_hits) / total
        flags = "".join("█" if hit else "·" for hit in context_hits)
        print(
            f"{label:16} @1={at1:.2f} @5={at5:.2f} @10={at10:.2f} "
            f"MRR={mrr:.2f} ctx3={context:.2f} {flags}"
        )


if __name__ == "__main__":
    main(*sys.argv[1:2])
