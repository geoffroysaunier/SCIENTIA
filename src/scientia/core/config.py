import os
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    data_dir: Path
    offline_only: bool = True


def default_data_dir(platform: str | None = None) -> Path:
    system = platform or sys.platform
    if system == "win32":
        base = os.environ.get("LOCALAPPDATA")
        root = Path(base) if base else Path.home() / "AppData/Local"
        return root / "scientia"
    if system == "darwin":
        return Path.home() / "Library/Application Support/scientia"
    return Path.home() / ".local/share/scientia"


def default_config() -> AppConfig:
    return AppConfig(
        data_dir=default_data_dir(),
        offline_only=True,
    )
