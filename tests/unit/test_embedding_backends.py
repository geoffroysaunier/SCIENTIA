import pytest

from scientia.core.config import AppConfig
from scientia.ingest.embeddings import (
    EmbeddingModelUnavailable,
    FastEmbedBackend,
    HashBackend,
    get_backend,
)


def test_hash_backend_is_selected_in_tests(tmp_path):
    assert isinstance(get_backend(AppConfig(data_dir=tmp_path)), HashBackend)


def test_fastembed_backend_uses_data_dir_cache(tmp_path, monkeypatch):
    monkeypatch.delenv("SCIENTIA_EMBEDDING_BACKEND")

    backend = get_backend(AppConfig(data_dir=tmp_path))

    assert isinstance(backend, FastEmbedBackend)
    assert backend.cache_dir == tmp_path / "models" / "fastembed"


def test_unknown_backend_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setenv("SCIENTIA_EMBEDDING_BACKEND", "inconnu")

    with pytest.raises(ValueError):
        get_backend(AppConfig(data_dir=tmp_path))


def test_fastembed_backend_refuses_missing_model(tmp_path):
    backend = FastEmbedBackend(tmp_path / "vide")

    with pytest.raises(EmbeddingModelUnavailable):
        backend.embed(["texte"])
