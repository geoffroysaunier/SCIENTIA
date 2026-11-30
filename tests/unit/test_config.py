from pathlib import Path

from scientia.core.config import default_config


def test_default_config_uses_local_data_directory():
    config = default_config()

    assert isinstance(config.data_dir, Path)
    assert config.offline_only is True
