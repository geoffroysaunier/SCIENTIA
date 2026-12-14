import socket
from dataclasses import dataclass
from typing import Any, cast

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
    """Lève NetworkDisabledError tant que le mode hors ligne est imposé.

    À appeler avant tout accès réseau : refus si la politique ou la configuration
    est en mode hors ligne.
    """
    policy = policy or OfflinePolicy()
    config = config or default_config()

    if policy.offline_only or config.offline_only:
        raise NetworkDisabledError(
            "Réseau désactivé : SCIENTIA fonctionne en mode hors ligne strict."
        )


class BlockedSocket(socket.socket):
    def __init__(self, *args, **kwargs):
        raise NetworkDisabledError(
            "Création de socket refusée : mode hors ligne strict."
        )


def block_socket() -> None:
    """Empêche toute création de socket réseau tant que le mode hors ligne est actif."""

    cast(Any, socket).socket = BlockedSocket
