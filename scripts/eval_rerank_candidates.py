import json
import resource
import sys
import time
from pathlib import Path

from eval_rerank import CACHE, MODEL, coverage
from eval_retrieval import first_hit
from fastembed.rerank.cross_encoder import TextCrossEncoder

from scientia.chat.context import is_reference_chunk
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.semantic import search_chunks

COUNTS = (8, 12, 16, 24)
POOL = 40


def main(path: str = "eval/retrieval.json") -> None:
    cases = json.loads(Path(path).read_text(encoding="utf-8"))
    config = default_config()
    permissions = create_permissions("ingest:search", "ingest:embed")

    start = time.perf_counter()
    encoder = TextCrossEncoder(model_name=MODEL, cache_dir=str(CACHE))
    print(f"chargement du reclasseur : {time.perf_counter() - start:.1f} s")

    searched = [
        search_chunks(
            case["question"],
            config=config,
            permissions=permissions,
            limit=POOL,
            hybrid=True,
        )
        for case in cases
    ]

    for count in COUNTS:
        reranked = []
        start = time.perf_counter()

        for case, results in zip(cases, searched):
            pool = [item for item in results if not is_reference_chunk(item.text)]
            pool = pool[:count]
            scores = list(
                encoder.rerank(case["question"], [item.text for item in pool])
            )
            order = sorted(zip(scores, pool), key=lambda pair: pair[0], reverse=True)
            reranked.append([item for _, item in order])

        per_question = (time.perf_counter() - start) / len(cases)
        ranks = [
            first_hit(pool[:10], case["expected"])
            for case, pool in zip(cases, reranked)
        ]
        found = [rank for rank in ranks if rank is not None]
        mrr = sum(1 / rank for rank in found) / len(ranks)
        ctx3 = sum(coverage(cases, reranked, config, 3, 0)) / len(cases)
        ctx4 = sum(coverage(cases, reranked, config, 4, 0)) / len(cases)
        print(
            f"candidats={count:2d} {per_question:5.1f} s/question "
            f"MRR={mrr:.2f} ctx3={ctx3:.2f} ctx4={ctx4:.2f} {ranks}"
        )

    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    print(f"mémoire maximale du processus : {peak:.0f} Mo")


if __name__ == "__main__":
    main(*sys.argv[1:2])
