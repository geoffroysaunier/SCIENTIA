import pytest

from scientia.core.config import AppConfig
from scientia.core.offline import (
    NetworkDisabledError,
    OfflinePolicy,
    guard_network,
)


def test_default_policy_is_offline():
    policy = OfflinePolicy()

    assert policy.offline_only is True
    assert policy.allow_network() is False


def test_guard_network_blocks_offline_mode(tmp_path):
    policy = OfflinePolicy(offline_only=True)
    config = AppConfig(data_dir=tmp_path, offline_only=True)

    with pytest.raises(NetworkDisabledError):
        guard_network(policy, config)


def test_guard_network_allows_online_mode(tmp_path):
    policy = OfflinePolicy(offline_only=False)
    config = AppConfig(data_dir=tmp_path, offline_only=False)

    guard_network(policy, config)

def test_block_socket_refuses_socket_creation(monkeypatch):
    import socket

    import pytest

    from scientia.core.offline import NetworkDisabledError, block_socket

    monkeypatch.setattr(socket, "socket", socket.socket)

    block_socket()

    with pytest.raises(NetworkDisabledError):
        socket.socket()
