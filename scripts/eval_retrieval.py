import json
import re
import sys
from pathlib import Path

from scientia.chat.context import is_reference_chunk
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.semantic import search_chunks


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


def main(path: str = "eval/retrieval.json", depth: int = 10) -> None:
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    config = default_config()
    permissions = create_permissions("ingest:search", "ingest:embed")

    for hybrid in (False, True):
        ranks = []

        for case in cases:
            results = search_chunks(
                case["question"],
                config=config,
                permissions=permissions,
                limit=depth,
                hybrid=hybrid,
            )
            ranks.append(first_hit(results, case["expected"]))

        found = [rank for rank in ranks if rank is not None]
        recall = sum(1 for rank in found if rank <= 5) / len(ranks)
        mrr = sum(1 / rank for rank in found) / len(ranks)
        label = "hybride" if hybrid else "vectoriel"
        print(f"{label:10} rappel@5={recall:.2f}  MRR={mrr:.2f}  rangs={ranks}")


if __name__ == "__main__":
    main(*sys.argv[1:2])
