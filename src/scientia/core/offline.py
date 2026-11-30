import socket
from dataclasses import dataclass

from scientia.core.config import AppConfig, default_config
from scientia.core.permissions import PermissionDenied


class NetworkDisabledError(PermissionDenied):
    pass


@dataclass(frozen=True)
class OfflinePolicy:
    offline_only: bool = True

    def allow_network(self) -> bool:
        return not self.offline_only


def guard_network(
    policy: OfflinePolicy | None = None,
    config: AppConfig | None = None,
) -> None:
    policy = policy or OfflinePolicy()
    config = config or default_config()

    if policy.offline_only or config.offline_only:
        raise NetworkDisabledError(
            "Réseau désactivé : SCIENTIA fonctionne en mode hors ligne strict."
        )


def block_socket() -> None:
    """Empêche toute création de socket réseau tant que le mode hors ligne est actif."""

    original_socket = socket.socket

    class BlockedSocket(original_socket):
        def __init__(self, *args, **kwargs):
            raise NetworkDisabledError(
                "Création de socket refusée : mode hors ligne strict."
            )

    socket.socket = BlockedSocket
