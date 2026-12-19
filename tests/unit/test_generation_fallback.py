from types import SimpleNamespace

from scientia.chat import generation
from scientia.chat.generation import GENERATION_ENV, get_generation_backend
from scientia.chat.generation_models import generation_model_path
from scientia.chat.profiles import PROFILES, HardwareInfo
from scientia.core.config import AppConfig

LARGE_MEMORY = HardwareInfo(total_ram_mib=8000, available_ram_mib=5000, cpu_count=4)


def _install_small_model(tmp_path, monkeypatch):
    monkeypatch.setattr(
        generation, "importlib", SimpleNamespace(import_module=lambda name: object())
    )
    config = AppConfig(data_dir=tmp_path)
    small = PROFILES[0]
    path = generation_model_path(small, config)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"x")

    return config, small


def test_falls_back_to_a_downloaded_smaller_profile(tmp_path, monkeypatch):
    monkeypatch.delenv(GENERATION_ENV, raising=False)
    config, small = _install_small_model(tmp_path, monkeypatch)

    backend = get_generation_backend(config, LARGE_MEMORY)

    assert backend is not None
    assert backend.name == small.key


def test_an_explicit_choice_is_not_replaced_by_a_fallback(tmp_path, monkeypatch):
    config, _ = _install_small_model(tmp_path, monkeypatch)
    monkeypatch.setenv(GENERATION_ENV, PROFILES[1].key)

    assert get_generation_backend(config, LARGE_MEMORY) is None
