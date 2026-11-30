import logging
from pathlib import Path

from scientia.core.config import AppConfig, default_config


def setup_logging(config: AppConfig | None = None) -> logging.Logger:
    config = config or default_config()
    config.data_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("scientia")
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        handler = logging.FileHandler(config.data_dir / "scientia.log")
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)

    return logger
