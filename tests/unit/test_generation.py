from types import SimpleNamespace
from typing import ClassVar

import pytest

from scientia.chat.generation import (
    GENERATION_ENV,
    LlamaCppBackend,
    get_generation_backend,
    select_profile,
)
from scientia.chat.generation_models import generation_model_path
from scientia.chat.profiles import PROFILES, HardwareInfo
from scientia.core.config import AppConfig

SMALL = PROFILES[0]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    monkeypatch.delenv(GENERATION_ENV, raising=False)


class FakeLlama:
    created: ClassVar[list] = []

    def __init__(self, **kwargs):
        FakeLlama.created.append(kwargs)

    def create_chat_completion(self, messages, max_tokens, temperature):
        self.last = (messages, max_tokens, temperature)
        return {"choices": [{"message": {"content": "  réponse  "}}]}


def test_profile_follows_the_hardware():
    assert select_profile(HardwareInfo(4000, 3289, 16)).key == "qwen2.5-1.5b"
    assert select_profile(HardwareInfo(9000, 8000, 8)).key == "qwen2.5-3b"
    assert select_profile(HardwareInfo(1000, 800, 4)) is None


def test_environment_forces_or_disables_the_profile(monkeypatch):
    monkeypatch.setenv(GENERATION_ENV, "qwen2.5-3b")
    assert select_profile(HardwareInfo(1000, 800, 4)).key == "qwen2.5-3b"

    monkeypatch.setenv(GENERATION_ENV, "none")
    assert select_profile(HardwareInfo(9000, 8000, 8)) is None

    monkeypatch.setenv(GENERATION_ENV, "inconnu")
    with pytest.raises(ValueError):
        select_profile()


def test_no_backend_without_the_model_file(tmp_path, monkeypatch):
    monkeypatch.setenv(GENERATION_ENV, SMALL.key)
    config = AppConfig(data_dir=tmp_path)

    assert get_generation_backend(config, HardwareInfo(4000, 3289, 16)) is None


def test_no_backend_without_the_engine(tmp_path, monkeypatch):
    monkeypatch.setenv(GENERATION_ENV, SMALL.key)
    config = AppConfig(data_dir=tmp_path)
    path = generation_model_path(SMALL, config)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"gguf")

    def missing(name):
        raise ImportError(name)

    monkeypatch.setattr("scientia.chat.generation.importlib.import_module", missing)

    assert get_generation_backend(config, HardwareInfo(4000, 3289, 16)) is None


def test_backend_loads_lazily_and_generates(tmp_path, monkeypatch):
    monkeypatch.setenv(GENERATION_ENV, SMALL.key)
    config = AppConfig(data_dir=tmp_path)
    path = generation_model_path(SMALL, config)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"gguf")
    FakeLlama.created.clear()
    monkeypatch.setattr(
        "scientia.chat.generation.importlib.import_module",
        lambda name: SimpleNamespace(Llama=FakeLlama),
    )

    backend = get_generation_backend(config, HardwareInfo(4000, 3289, 16))

    assert isinstance(backend, LlamaCppBackend)
    assert backend.name == SMALL.key
    assert FakeLlama.created == []

    assert backend.generate("système", "question", max_tokens=50) == "réponse"
    assert FakeLlama.created == [
        {
            "model_path": str(path),
            "n_ctx": SMALL.context_tokens,
            "n_threads": 16,
            "verbose": False,
        }
    ]
