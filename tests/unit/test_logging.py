from scientia.core.config import AppConfig
from scientia.core.logging import setup_logging


def test_setup_logging_creates_log_file(tmp_path):
    config = AppConfig(data_dir=tmp_path)
    logger = setup_logging(config)

    logger.info("Test de journalisation")

    log_file = tmp_path / "scientia.log"

    assert log_file.exists()
    assert "Test de journalisation" in log_file.read_text(encoding="utf-8")
