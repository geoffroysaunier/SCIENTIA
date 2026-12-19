import pytest

from scientia.chat.generation_models import (
    fetch_generation_model,
    generation_model_path,
)
from scientia.chat.profiles import PROFILES
from scientia.core.config import AppConfig
from scientia.core.offline import NetworkDisabledError, OfflinePolicy
from scientia.core.permissions import PermissionDenied, create_permissions

PROFILE = PROFILES[0]


def test_fetch_is_refused_offline(tmp_path):
    config = AppConfig(data_dir=tmp_path, offline_only=True)

    with pytest.raises(NetworkDisabledError):
        fetch_generation_model(
            PROFILE,
            config,
            create_permissions("models:download"),
            OfflinePolicy(offline_only=True),
        )


def test_fetch_requires_permission(tmp_path):
    config = AppConfig(data_dir=tmp_path, offline_only=False)

    with pytest.raises(PermissionDenied):
        fetch_generation_model(PROFILE, config, None, OfflinePolicy(offline_only=False))


def test_fetch_downloads_into_the_profile_directory(tmp_path, monkeypatch):
    config = AppConfig(data_dir=tmp_path, offline_only=False)
    calls = []

    def fake_download(repo_id, filename, local_dir):
        calls.append((repo_id, filename, local_dir))
        target = tmp_path / "fichier.gguf"
        target.write_bytes(b"gguf")
        return str(target)

    monkeypatch.setattr("huggingface_hub.hf_hub_download", fake_download)

    path = fetch_generation_model(
        PROFILE,
        config,
        create_permissions("models:download"),
        OfflinePolicy(offline_only=False),
    )

    expected_dir = generation_model_path(PROFILE, config).parent

    assert path.name == "fichier.gguf"
    assert calls == [(PROFILE.repo_id, PROFILE.filename, str(expected_dir))]
    assert expected_dir.is_dir()
