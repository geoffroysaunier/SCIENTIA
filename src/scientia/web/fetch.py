import urllib.error
import urllib.request
from dataclasses import dataclass
from http.client import HTTPException, HTTPMessage
from typing import IO, Any, Protocol
from urllib.parse import urlparse

from scientia.core.config import AppConfig
from scientia.core.offline import OfflinePolicy, guard_network
from scientia.core.permissions import Permissions, check_permission
from scientia.web.controlled_search import is_domain_allowed

ALLOWED_CONTENT_TYPES = frozenset(
    {"text/html", "text/plain", "application/xhtml+xml"}
)
DEFAULT_MAX_BYTES = 1_000_000
DEFAULT_TIMEOUT = 10.0
USER_AGENT = "SCIENTIA (outil de recherche local)"


class FetchRefusedError(ValueError):
    pass

class FetchFailedError(RuntimeError):
    """La connexion a échoué : erreur HTTP, réseau ou délai dépassé."""

@dataclass(frozen=True)
class FetchRequest:
    url: str
    hostname: str


@dataclass(frozen=True)
class FetchedPage:
    url: str
    final_url: str
    content_type: str
    text: str
    content: bytes = b""

class Opener(Protocol):
    def open(self, fullurl: Any, data: Any = None, timeout: float = ...) -> Any: ...


def _check_url(url: str, allowed_domains: list[str]) -> None:
    parsed = urlparse(url)

    if parsed.scheme.lower() != "https":
        raise FetchRefusedError("Seules les URL https sont autorisées")

    if parsed.username is not None or parsed.password is not None:
        raise FetchRefusedError("Les identifiants dans l'URL sont interdits")

    if not is_domain_allowed(url, allowed_domains):
        raise FetchRefusedError("Domaine non autorisé pour la récupération")


def validate_fetch_request(
    url: str,
    allowed_domains: list[str],
    permissions: Permissions | None = None,
    policy: OfflinePolicy | None = None,
    config: AppConfig | None = None,
) -> FetchRequest:
    check_permission(permissions or Permissions(), "web:fetch")
    _check_url(url, allowed_domains)
    guard_network(policy, config)

    hostname = urlparse(url).hostname
    assert hostname is not None
    return FetchRequest(url=url, hostname=hostname.lower())


class AllowedRedirectHandler(urllib.request.HTTPRedirectHandler):
    def __init__(self, allowed_domains: list[str]) -> None:
        super().__init__()
        self._allowed_domains = list(allowed_domains)

    def redirect_request(
        self,
        req: urllib.request.Request,
        fp: IO[bytes],
        code: int,
        msg: str,
        headers: HTTPMessage,
        newurl: str,
    ) -> urllib.request.Request | None:
        _check_url(newurl, self._allowed_domains)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_page(
    url: str,
    allowed_domains: list[str],
    permissions: Permissions | None = None,
    policy: OfflinePolicy | None = None,
    config: AppConfig | None = None,
    *,
    opener: Opener | None = None,
    max_bytes: int = DEFAULT_MAX_BYTES,
    timeout: float = DEFAULT_TIMEOUT,
    content_types: frozenset[str] = ALLOWED_CONTENT_TYPES,
    accept: str = "text/html, text/plain",
    extra_headers: dict[str, str] | None = None,
) -> FetchedPage:
    request = validate_fetch_request(
        url, allowed_domains, permissions, policy, config
    )

    if opener is None:
        opener = urllib.request.build_opener(
            AllowedRedirectHandler(allowed_domains)
        )

    http_request = urllib.request.Request(
        request.url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": accept,
            **(extra_headers or {}),
        },
    )

    try:
        with opener.open(http_request, timeout=timeout) as response:
            final_url = response.geturl()
            _check_url(final_url, allowed_domains)

            content_type = response.headers.get_content_type()
            if content_type not in content_types:
                raise FetchRefusedError(
                    f"Type de contenu refusé : {content_type}"
                )

            raw = response.read(max_bytes + 1)
            if len(raw) > max_bytes:
                raise FetchRefusedError("Page trop volumineuse")

            charset = response.headers.get_content_charset() or "utf-8"
    except urllib.error.HTTPError as exc:
        raise FetchFailedError(
            f"Le serveur a répondu avec le code {exc.code}"
        ) from exc
    except TimeoutError as exc:
        raise FetchFailedError("Délai dépassé") from exc
    except (OSError, HTTPException) as exc:
        raise FetchFailedError(f"Échec de la connexion : {exc}") from exc

    try:
        text = raw.decode(charset, errors="replace")
    except LookupError:
        text = raw.decode("utf-8", errors="replace")

    return FetchedPage(
        url=request.url,
        final_url=final_url,
        content_type=content_type,
        text=text,
        content=raw,
    )
