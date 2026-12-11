import socket

import pytest

from scientia.cli.entrypoint import run
from scientia.core.offline import NetworkDisabledError


def test_run_blocks_sockets_and_exits_with_main_status(monkeypatch):
    monkeypatch.setattr(socket, "socket", socket.socket)

    with pytest.raises(SystemExit) as error:
        run([])

    assert error.value.code == 0

    with pytest.raises(NetworkDisabledError):
        socket.socket()
