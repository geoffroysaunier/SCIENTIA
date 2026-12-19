import os
import time

from fastembed.rerank.cross_encoder import TextCrossEncoder

from scientia.chat.context import is_reference_chunk
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.rerank import RERANK_CANDIDATES, RERANK_MODEL, rerank_cache_dir
from scientia.search.semantic import search_chunks

QUESTION = "Comment définit-on la chaleur stochastique pour une trajectoire ?"

config = default_config()
permissions = create_permissions("ingest:search", "ingest:embed")
results = search_chunks(QUESTION, config=config, permissions=permissions, limit=24)
pool = [item for item in results if not is_reference_chunk(item.text)]
documents = [item.text for item in pool[:RERANK_CANDIDATES]]
cpus = os.cpu_count() or 1
print(f"{cpus} processeurs logiques, {len(documents)} candidats")

for threads in sorted({2, 4, 8, cpus}):
    start = time.perf_counter()
    encoder = TextCrossEncoder(
        model_name=RERANK_MODEL,
        cache_dir=str(rerank_cache_dir(config)),
        local_files_only=True,
        threads=threads,
    )
    load = time.perf_counter() - start
    timings = []

    for _ in range(2):
        start = time.perf_counter()
        list(encoder.rerank(QUESTION, documents))
        timings.append(time.perf_counter() - start)

    print(
        f"threads={threads:2d} chargement={load:4.1f} s "
        f"calcul={timings[0]:4.1f} s puis {timings[1]:4.1f} s"
    )
    del encoder
