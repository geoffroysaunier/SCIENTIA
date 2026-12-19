import resource
import sys
import time
from pathlib import Path

from scientia.chat import answers
from scientia.chat.generation import get_generation_backend
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.rerank import get_reranker

QUESTION = "Comment définit-on la chaleur stochastique pour une trajectoire ?"


def memory() -> str:
    values = {}

    for line in Path("/proc/meminfo").read_text(encoding="utf-8").splitlines():
        key, _, rest = line.partition(":")
        values[key] = int(rest.split()[0]) // 1024

    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024
    swap = values["SwapTotal"] - values["SwapFree"]
    return f"disponible={values['MemAvailable']} Mo swap={swap} Mo pic={peak} Mo"


def timed(name, function):
    def wrapper(*args, **kwargs):
        start = time.perf_counter()

        try:
            return function(*args, **kwargs)
        finally:
            elapsed = time.perf_counter() - start
            print(f"  {name:14} {elapsed:5.1f} s  {memory()}", file=sys.stderr)

    return wrapper


answers.search_chunks = timed("recherche", answers.search_chunks)
answers._rerank = timed("reclassement", answers._rerank)
answers._generate_answer = timed("génération", answers._generate_answer)

config = default_config()
permissions = create_permissions(
    "chat:answer", "chat:generate", "ingest:search", "ingest:embed"
)

for attempt in (1,):
    print(f"passage {attempt} ({memory()})", file=sys.stderr)
    start = time.perf_counter()
    answers.answer_question(
        QUESTION,
        config=config,
        permissions=permissions,
        generation=get_generation_backend(config),
        reranker=get_reranker(config),
    )
    print(f"  total          {time.perf_counter() - start:5.1f} s", file=sys.stderr)
