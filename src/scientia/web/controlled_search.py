from dataclasses import dataclass
from urllib.parse import quote_plus, urlparse

from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class ControlledSearchRequest:
    query: str
    allowed_domains: tuple[str, ...]
    url: str


def is_domain_allowed(
    url: str,
    allowed_domains: list[str],
) -> bool:
    hostname = urlparse(url).hostname

    if hostname is None:
        return False

    hostname = hostname.lower()

    return any(
        hostname == domain.lower()
        or hostname.endswith(f".{domain.lower()}")
        for domain in allowed_domains
    )


def build_search_url(
    query: str,
    allowed_domains: list[str],
    permissions: Permissions | None = None,
) -> ControlledSearchRequest:
    check_permission(permissions or Permissions(), "web:search")

    query = query.strip()

    if not query:
        raise ValueError("La requête de recherche ne peut pas être vide")

    if not allowed_domains:
        raise ValueError(
            "Aucun domaine autorisé n'est configuré pour la recherche web"
        )

    domains = tuple(sorted(set(allowed_domains)))
    domain_filter = " OR ".join(
        f"site:{domain}"
        for domain in domains
    )

    url = (
        "https://duckduckgo.com/?q="
        + quote_plus(f"{query} ({domain_filter})")
    )

    return ControlledSearchRequest(
        query=query,
        allowed_domains=domains,
        url=url,
    )
