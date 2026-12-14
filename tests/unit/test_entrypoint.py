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


def test_run_keeps_sockets_when_not_offline(monkeypatch, tmp_path):
    from scientia.cli import entrypoint
    from scientia.core.config import AppConfig

    blocked = []
    monkeypatch.setattr(
        entrypoint,
        "default_config",
        lambda: AppConfig(data_dir=tmp_path, offline_only=False),
    )
    monkeypatch.setattr(entrypoint, "block_socket", lambda: blocked.append(True))
    monkeypatch.setattr(entrypoint, "main", lambda argv=None: 0)

    with pytest.raises(SystemExit) as error:
        run([])

    assert error.value.code == 0
    assert blocked == []
