import hashlib
import math
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Protocol

from scientia.core.config import AppConfig, default_config
from scientia.core.permissions import Permissions, check_permission

BACKEND_ENV = "SCIENTIA_EMBEDDING_BACKEND"
HASH_MODEL_NAME = "legacy-sha256-64"
HASH_DIMENSION = 64
FASTEMBED_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


class EmbeddingModelUnavailable(RuntimeError):
    pass


class EmbeddingBackend(Protocol):
    name: str

    def embed(self, texts: list[str]) -> list[list[float]]: ...


class HashBackend:
    """Vecteurs factices déterministes, réservés aux tests."""

    name = HASH_MODEL_NAME

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [_hash_vector(text) for text in texts]


class FastEmbedBackend:
    name = FASTEMBED_MODEL_NAME

    def __init__(self, cache_dir: Path) -> None:
        self.cache_dir = cache_dir
        self._model: Any = None

    def _load(self) -> Any:
        if self._model is None:
            from fastembed import TextEmbedding

            try:
                self._model = TextEmbedding(
                    self.name,
                    cache_dir=str(self.cache_dir),
                    local_files_only=True,
                )
            except ValueError as error:
                raise EmbeddingModelUnavailable(
                    f"Modèle d'embeddings absent du cache : {self.cache_dir}"
                ) from error

        return self._model

    def embed(self, texts: list[str]) -> list[list[float]]:
        model = self._load()
        return [[float(value) for value in vector] for vector in model.embed(texts)]


def _hash_vector(text: str) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    values = [
        (digest[index % len(digest)] / 255.0) * 2.0 - 1.0 for index in range(HASH_DIMENSION)
    ]
    norm = math.sqrt(sum(value * value for value in values))
    return [value / norm for value in values]


@lru_cache(maxsize=4)
def _fastembed_backend(cache_dir: Path) -> FastEmbedBackend:
    return FastEmbedBackend(cache_dir)


def get_backend(config: AppConfig | None = None) -> EmbeddingBackend:
    choice = os.environ.get(BACKEND_ENV, "fastembed")

    if choice == "hash":
        return HashBackend()

    if choice == "fastembed":
        data_dir = (config or default_config()).data_dir
        return _fastembed_backend(data_dir / "models" / "fastembed")

    raise ValueError(f"Backend d'embeddings inconnu : {choice}")


def embed_texts(
    texts: list[str],
    permissions: Permissions | None = None,
    config: AppConfig | None = None,
) -> list[list[float]]:
    check_permission(permissions or Permissions(), "ingest:embed")

    if any(not text.strip() for text in texts):
        raise ValueError("Le texte à vectoriser ne peut pas être vide")

    return get_backend(config).embed(texts)


def embed_text(
    text: str,
    permissions: Permissions | None = None,
    config: AppConfig | None = None,
) -> list[float]:
    return embed_texts([text], permissions=permissions, config=config)[0]
