import importlib
import os
from pathlib import Path
from typing import Any, Protocol

from scientia.chat.generation_models import generation_model_path
from scientia.chat.profiles import (
    PROFILES,
    HardwareInfo,
    ModelProfile,
    detect_hardware,
    recommend_profile,
)
from scientia.core.config import AppConfig

GENERATION_ENV = "SCIENTIA_GENERATION_MODEL"
DISABLED = "none"


class GenerationBackend(Protocol):
    name: str

    def generate(self, system: str, user: str, max_tokens: int = 400) -> str: ...


class LlamaCppBackend:
    def __init__(self, profile: ModelProfile, model_path: Path, threads: int, module: Any) -> None:
        self.name = profile.key
        self._profile = profile
        self._model_path = model_path
        self._threads = threads
        self._module = module
        self._llm: Any = None

    def _load(self) -> Any:
        if self._llm is None:
            self._llm = self._module.Llama(
                model_path=str(self._model_path),
                n_ctx=self._profile.context_tokens,
                n_threads=self._threads,
                verbose=False,
            )

        return self._llm

    def generate(self, system: str, user: str, max_tokens: int = 400) -> str:
        output = self._load().create_chat_completion(
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_tokens=max_tokens,
            temperature=0.0,
        )

        return str(output["choices"][0]["message"]["content"]).strip()


def select_profile(hardware: HardwareInfo | None = None) -> ModelProfile | None:
    wanted = os.environ.get(GENERATION_ENV)

    if wanted == DISABLED:
        return None

    if wanted:
        for profile in PROFILES:
            if profile.key == wanted:
                return profile

        known = ", ".join(profile.key for profile in PROFILES)
        raise ValueError(f"Modèle de génération inconnu : {wanted} (connus : {known})")

    return recommend_profile(hardware or detect_hardware())


GENERATION_THREADS_ENV = "SCIENTIA_GENERATION_THREADS"


def _generation_threads(hardware: HardwareInfo | None) -> int:
    value = os.environ.get(GENERATION_THREADS_ENV, "").strip()

    if value:
        try:
            number = int(value)
        except ValueError:
            number = 0

        if number < 1:
            raise ValueError(
                f"{GENERATION_THREADS_ENV} doit être un entier strictement positif : "
                f"{value!r}"
            )

        return number

    detected = hardware or detect_hardware()

    return detected.physical_cores or detected.cpu_count


def _downloaded_fallback(
    profile: ModelProfile, config: AppConfig | None
) -> tuple[ModelProfile, Path] | None:
    smaller = sorted(
        (item for item in PROFILES if item.min_available_mib < profile.min_available_mib),
        key=lambda item: item.min_available_mib,
        reverse=True,
    )

    for candidate in smaller:
        path = generation_model_path(candidate, config)

        if path.is_file():
            return candidate, path

    return None


def get_generation_backend(
    config: AppConfig | None = None,
    hardware: HardwareInfo | None = None,
) -> GenerationBackend | None:
    profile = select_profile(hardware)

    if profile is None:
        return None

    model_path = generation_model_path(profile, config)

    if not model_path.is_file():
        if os.environ.get(GENERATION_ENV):
            return None

        fallback = _downloaded_fallback(profile, config)

        if fallback is None:
            return None

        profile, model_path = fallback

    try:
        module = importlib.import_module("llama_cpp")
    except ImportError:
        return None

    threads = _generation_threads(hardware)

    return LlamaCppBackend(profile, model_path, threads, module)
