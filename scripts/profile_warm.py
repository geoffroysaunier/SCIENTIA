import sys
import time
from pathlib import Path

from scientia.chat import answers
from scientia.chat.generation import get_generation_backend
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.rerank import get_reranker

QUESTIONS = (
    "Comment définit-on la chaleur stochastique pour une trajectoire ?",
    "Qu'est-ce que l'égalité de Jarzynski ?",
    "Qu'est-ce que le principe de Landauer et qui l'a établi ?",
)


def available() -> int:
    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        if line.startswith("MemAvailable"):
            return int(line.split()[1]) // 1024

    return 0


def timed(name, function):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()

        try:
            return function(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            print(f"    {name:12} {elapsed:5.1f} s  disponible={available()} Mo")

    return wrapper


answers.search_chunks = timed("recherche", answers.search_chunks)
answers._rerank = timed("reclassement", answers._rerank)
answers._generate_answer = timed("génération", answers._generate_answer)

config = default_config()
permissions = create_permissions(
    "chat:answer", "chat:generate", "ingest:search", "ingest:embed"
)
generation = get_generation_backend(config)
reranker = get_reranker(config)
print(
    f"génération : {generation.name if generation else None} ; "
    f"reclasseur : {reranker.name if reranker else None}"
)

if reranker is not None:
    reranker.close = lambda: None

for question in QUESTIONS:
    print(question)
    start = time.perf_counter()
    answer = answers.answer_question(
        question,
        config=config,
        permissions=permissions,
        generation=generation,
        reranker=reranker,
    )
    print(f"    total        {time.perf_counter() - start:5.1f} s")
    print(f"    {answer.text[:260]}", file=sys.stdout)
