import resource
import sys
import time

from fastembed.rerank.cross_encoder import TextCrossEncoder

from scientia.chat.context import is_reference_chunk
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.rerank import RERANK_CANDIDATES, RERANK_MODEL, rerank_cache_dir
from scientia.search.semantic import search_chunks

QUESTION = "Comment définit-on la chaleur stochastique pour une trajectoire ?"
arena = sys.argv[1] == "1"
threads = int(sys.argv[2])
batch = int(sys.argv[3])

config = default_config()
permissions = create_permissions("ingest:search", "ingest:embed")
results = search_chunks(QUESTION, config=config, permissions=permissions, limit=24)
documents = [
    item.text for item in results if not is_reference_chunk(item.text)
][:RERANK_CANDIDATES]
baseline = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024

encoder = TextCrossEncoder(
    model_name=RERANK_MODEL,
    cache_dir=str(rerank_cache_dir(config)),
    local_files_only=True,
    enable_cpu_mem_arena=arena,
    threads=threads,
)
timings = []

for _ in range(3):
    start = time.perf_counter()
    list(encoder.rerank(QUESTION, documents, batch_size=batch))
    timings.append(time.perf_counter() - start)

peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
print(
    f"threads={threads} lot={batch} avant={baseline} Mo pic={peak} Mo "
    f"calculs={[round(item, 1) for item in timings]}"
)
