from pathlib import Path

from scientia.chat.answers import answer_question
from scientia.chat.generation import get_generation_backend
from scientia.core.config import default_config
from scientia.core.permissions import create_permissions
from scientia.search.rerank import get_reranker

QUESTION = "Qu'est-ce que le principe de Landauer et qui l'a établi ?"


def rss_mib() -> int:
    for line in Path("/proc/self/status").read_text(encoding="utf-8").splitlines():
        if line.startswith("VmRSS"):
            return int(line.split()[1]) // 1024

    return 0


config = default_config()
permissions = create_permissions(
    "chat:answer", "chat:generate", "ingest:search", "ingest:embed"
)
generation = get_generation_backend(config)
reranker = get_reranker(config)

if reranker is not None:
    reranker.close = lambda: None

previous = 0

for index in range(1, 4):
    answer_question(
        QUESTION,
        config=config,
        permissions=permissions,
        generation=generation,
        reranker=reranker,
    )
    current = rss_mib()
    print(f"question {index}: RSS={current} Mo ({current - previous:+d})")
    previous = current

status = Path("/proc/self/status").read_text(encoding="utf-8")
print([line for line in status.splitlines() if line.startswith(("RssAnon", "RssFile"))])
