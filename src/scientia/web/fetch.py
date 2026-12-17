from dataclasses import dataclass
from urllib.parse import urlparse

from scientia.core.config import AppConfig
from scientia.core.offline import OfflinePolicy, guard_network
from scientia.core.permissions import Permissions, check_permission
from scientia.web.controlled_search import is_domain_allowed


class FetchRefusedError(ValueError):
    pass


@dataclass(frozen=True)
class FetchRequest:
    url: str
    hostname: str


def validate_fetch_request(
    url: str,
    allowed_domains: list[str],
    permissions: Permissions | None = None,
    policy: OfflinePolicy | None = None,
    config: AppConfig | None = None,
) -> FetchRequest:
    check_permission(permissions or Permissions(), "web:fetch")

    parsed = urlparse(url)

    if parsed.scheme.lower() != "https":
        raise FetchRefusedError("Seules les URL https sont autorisées")

    if parsed.username is not None or parsed.password is not None:
        raise FetchRefusedError("Les identifiants dans l'URL sont interdits")

    if not is_domain_allowed(url, allowed_domains):
        raise FetchRefusedError("Domaine non autorisé pour la récupération")

    guard_network(policy, config)

    assert parsed.hostname is not None
    return FetchRequest(url=url, hostname=parsed.hostname.lower())
