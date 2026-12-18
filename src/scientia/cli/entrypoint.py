import sys

from scientia.cli.main import main, requests_online
from scientia.core.config import default_config
from scientia.core.offline import block_socket


def run(argv: list[str] | None = None) -> None:
    if default_config().offline_only and not requests_online(argv):
        block_socket()
    sys.exit(main(argv))
