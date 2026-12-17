import os
from pathlib import Path

from scientia.core.config import default_config

REAL_HOME = Path(os.path.expanduser("~"))


def test_default_config_never_uses_real_home():
    data_dir = default_config().data_dir

    assert Path.home() != REAL_HOME
    assert data_dir.is_relative_to(Path.home())
