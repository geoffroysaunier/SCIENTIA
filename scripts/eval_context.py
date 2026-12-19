import json
import sys
from pathlib import Path

from eval_retrieval import normalize

from scientia.chat.context import select_passages
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.semantic import search_chunks

SHAPES = ((3, 1), (4, 1), (6, 0), (8, 0))
MODES = (("vectoriel", False), ("hybride w=1.0", True))
CANDIDATES = 24


def main(path: str = "eval/retrieval.json") -> None:
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    config = default_config()
    permissions = create_permissions("ingest:search", "ingest:embed")

    for label, hybrid in MODES:
        searched = [
            search_chunks(
                case["question"],
                config=config,
                permissions=permissions,
                limit=CANDIDATES,
                hybrid=hybrid,
            )
            for case in cases
        ]

        for count, window in SHAPES:
            hits = []
            sizes = []

            for case, results in zip(cases, searched):
                targets = [normalize(item) for item in case["expected"]]
                selected = select_passages(
                    results, config=config, max_passages=count, window=window
                )
                hits.append(
                    any(
                        target in normalize(passage.text)
                        for _, passage in selected
                        for target in targets
                    )
                )
                sizes.append(sum(len(passage.text) for _, passage in selected))

            flags = "".join("█" if hit else "·" for hit in hits)
            print(
                f"{label:14} passages={count} fenêtre={window} "
                f"ctx={sum(hits) / len(hits):.2f} "
                f"caractères moyens={sum(sizes) / len(sizes):.0f} {flags}"
            )


if __name__ == "__main__":
    main(*sys.argv[1:2])
