from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    data_dir: Path
    offline_only: bool = True


def default_config() -> AppConfig:
    return AppConfig(
        data_dir=Path.home() / ".local/share/scientia",
        offline_only=True,
    )
