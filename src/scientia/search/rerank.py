import gc
import importlib
import os
from pathlib import Path
from typing import Any, Protocol

from scientia.core.config import AppConfig, default_config
from scientia.core.offline import OfflinePolicy, guard_network
from scientia.core.permissions import Permissions, check_permission
from scientia.search.semantic import ChunkSearchResult

RERANK_MODEL = "BAAI/bge-reranker-v2-m3-int8"
RERANK_MODULE = "fastembed.rerank.cross_encoder"
RERANK_ENV = "SCIENTIA_RERANKER"
DISABLED = "none"
RERANK_CANDIDATES = 12


class Reranker(Protocol):
    name: str

    def score(self, query: str, documents: list[str]) -> list[float]: ...

    def close(self) -> None: ...


class FastEmbedReranker:
    name = RERANK_MODEL

    def __init__(self, cache_dir: Path, module: Any) -> None:
        self._cache_dir = cache_dir
        self._module = module
        self._encoder: Any = None

    def _load(self) -> Any:
        if self._encoder is None:
            self._encoder = self._module.TextCrossEncoder(
                model_name=RERANK_MODEL,
                cache_dir=str(self._cache_dir),
                local_files_only=True,
            )

        return self._encoder

    def score(self, query: str, documents: list[str]) -> list[float]:
        if not documents:
            return []

        return [float(value) for value in self._load().rerank(query, documents)]

    def close(self) -> None:
        self._encoder = None
        gc.collect()


def rerank_cache_dir(config: AppConfig | None = None) -> Path:
    return (config or default_config()).data_dir / "models" / "rerank"


def fetch_reranker(
    config: AppConfig,
    permissions: Permissions | None = None,
    policy: OfflinePolicy | None = None,
) -> Path:
    check_permission(permissions or Permissions(), "models:download")
    guard_network(policy, config)

    cache_dir = rerank_cache_dir(config)
    cache_dir.mkdir(parents=True, exist_ok=True)

    module = importlib.import_module(RERANK_MODULE)
    module.TextCrossEncoder(model_name=RERANK_MODEL, cache_dir=str(cache_dir))

    return cache_dir


def get_reranker(config: AppConfig | None = None) -> Reranker | None:
    if os.environ.get(RERANK_ENV) == DISABLED:
        return None

    cache_dir = rerank_cache_dir(config)

    if not cache_dir.is_dir() or not any(cache_dir.iterdir()):
        return None

    try:
        module = importlib.import_module(RERANK_MODULE)
    except ImportError:
        return None

    return FastEmbedReranker(cache_dir, module)


def rerank_results(
    question: str,
    results: list[ChunkSearchResult],
    reranker: Reranker,
    limit: int = RERANK_CANDIDATES,
) -> list[tuple[ChunkSearchResult, float]]:
    pool = results[:limit]

    if not pool:
        return []

    scores = reranker.score(question, [item.text for item in pool])
    ranked = sorted(zip(pool, scores), key=lambda pair: pair[1], reverse=True)

    return list(ranked)
