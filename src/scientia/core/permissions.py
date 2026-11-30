from dataclasses import dataclass, field


@dataclass(frozen=True)
class Permissions:
    allowed: frozenset[str] = field(default_factory=frozenset)


class PermissionDenied(Exception):
    pass


def create_permissions(*allowed: str) -> Permissions:
    return Permissions(allowed=frozenset(allowed))


def check_permission(permissions: Permissions, permission: str) -> None:
    if permission not in permissions.allowed:
        raise PermissionDenied(
            f"Permission refusée : {permission}. "
            "Aucune permission n'est accordée par défaut."
        )
