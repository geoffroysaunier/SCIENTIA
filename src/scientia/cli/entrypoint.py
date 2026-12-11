import sys

from scientia.cli.main import main
from scientia.core.config import default_config
from scientia.core.offline import block_socket


def run(argv: list[str] | None = None) -> None:
    if default_config().offline_only:
        block_socket()
    sys.exit(main(argv))
