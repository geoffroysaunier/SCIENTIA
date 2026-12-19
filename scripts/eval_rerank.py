import json
import sys
import time
from pathlib import Path

from eval_retrieval import first_hit, normalize
from fastembed.rerank.cross_encoder import TextCrossEncoder

from scientia.chat.context import is_reference_chunk, select_passages
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.semantic import search_chunks

MODEL = "BAAI/bge-reranker-v2-m3-int8"
CACHE = Path.home() / ".local/share/scientia/models/rerank"
CANDIDATES = 24
SHAPES = ((3, 0), (4, 0), (6, 0))


def coverage(cases, pools, config, count, window):
    hits = []

    for case, results in zip(cases, pools):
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

    return hits


def main(path: str = "eval/retrieval.json") -> None:
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    config = default_config()
    permissions = create_permissions("ingest:search", "ingest:embed")
    CACHE.mkdir(parents=True, exist_ok=True)

    start = time.perf_counter()
    encoder = TextCrossEncoder(model_name=MODEL, cache_dir=str(CACHE))
    print(f"chargement du reclasseur : {time.perf_counter() - start:.1f} s")

    searched = [
        search_chunks(
            case["question"],
            config=config,
            permissions=permissions,
            limit=CANDIDATES,
            hybrid=True,
        )
        for case in cases
    ]

    reranked = []
    start = time.perf_counter()

    for case, results in zip(cases, searched):
        pool = [item for item in results if not is_reference_chunk(item.text)]
        scores = list(encoder.rerank(case["question"], [item.text for item in pool]))
        order = sorted(zip(scores, pool), key=lambda pair: pair[0], reverse=True)
        reranked.append([item for _, item in order])

    per_question = (time.perf_counter() - start) / len(cases)
    print(f"reclassement : {per_question:.1f} s par question ({CANDIDATES} candidats)")

    for label, pools in (("hybride", searched), ("hybride+rerank", reranked)):
        ranks = [
            first_hit(pool[:10], case["expected"]) for case, pool in zip(cases, pools)
        ]
        found = [rank for rank in ranks if rank is not None]
        total = len(ranks)
        print(
            f"{label:15} @1={sum(1 for r in found if r <= 1) / total:.2f} "
            f"@5={sum(1 for r in found if r <= 5) / total:.2f} "
            f"@10={len(found) / total:.2f} "
            f"MRR={sum(1 / r for r in found) / total:.2f}  {ranks}"
        )

        for count, window in SHAPES:
            hits = coverage(cases, pools, config, count, window)
            flags = "".join("█" if hit else "·" for hit in hits)
            print(
                f"{label:15} passages={count} fenêtre={window} "
                f"ctx={sum(hits) / len(hits):.2f} {flags}"
            )


if __name__ == "__main__":
    main(*sys.argv[1:2])
