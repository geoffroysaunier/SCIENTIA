import pytest

from scientia.cli.main import requests_online
from scientia.core.config import AppConfig
from scientia.core.offline import NetworkDisabledError, OfflinePolicy
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.embeddings import fetch_embedding_model

ALLOWED = create_permissions("models:download")


def test_fetch_requires_permission(tmp_path):
    config = AppConfig(data_dir=tmp_path, offline_only=False)

    with pytest.raises(PermissionDenied):
        fetch_embedding_model(config, None, OfflinePolicy(offline_only=False))


def test_fetch_refused_in_offline_mode(tmp_path):
    config = AppConfig(data_dir=tmp_path)

    with pytest.raises(NetworkDisabledError):
        fetch_embedding_model(config, ALLOWED, OfflinePolicy())


def test_fetch_downloads_into_data_dir(tmp_path, monkeypatch):
    calls = []

    class FakeTextEmbedding:
        def __init__(self, name, **kwargs):
            calls.append((name, kwargs))

    monkeypatch.setattr("fastembed.TextEmbedding", FakeTextEmbedding)
    config = AppConfig(data_dir=tmp_path, offline_only=False)

    path = fetch_embedding_model(config, ALLOWED, OfflinePolicy(offline_only=False))

    assert path == tmp_path / "models" / "fastembed"
    assert calls[0][1]["cache_dir"] == str(path)
    assert "local_files_only" not in calls[0][1]


def test_models_fetch_requests_online_only_with_flag():
    assert requests_online(["models", "fetch", "--online"]) is True
    assert requests_online(["models", "fetch"]) is False
