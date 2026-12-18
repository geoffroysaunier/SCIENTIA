import json
import os
from dataclasses import dataclass
from urllib.parse import urlencode, urlparse

from scientia.core.config import AppConfig
from scientia.core.offline import OfflinePolicy
from scientia.core.permissions import Permissions
from scientia.web.fetch import Opener, fetch_page

API_HOST = "api.openalex.org"
API_URL = f"https://{API_HOST}/works"
API_KEY_ENV = "OPENALEX_API_KEY"
MAX_RESULTS = 25
SORTS = {
    "citations": "cited_by_count:desc",
    "relevance": "relevance_score:desc",
}
MAX_AUTHORS = 5
MAX_RESPONSE_BYTES = 5_000_000
SELECT = (
    "id,doi,title,publication_year,type,cited_by_count,"
    "authorships,open_access,best_oa_location"
)


class OpenAlexError(ValueError):
    """Requête ou réponse OpenAlex invalide."""


@dataclass(frozen=True)
class Candidate:
    openalex_id: str
    title: str
    authors: tuple[str, ...]
    year: int | None
    work_type: str
    doi: str | None
    citations: int
    oa_status: str | None
    license: str | None
    version: str | None
    pdf_url: str | None
    landing_url: str | None
    author_count: int = 0

    @property
    def pdf_host(self) -> str | None:
        return urlparse(self.pdf_url).hostname if self.pdf_url else None

def _text(value: object) -> str | None:
    return value if isinstance(value, str) and value else None


def build_search_url(
    query: str,
    *,
    work_type: str | None = None,
    open_access_only: bool = True,
    limit: int = 10,
    sort: str = "citations",
) -> str:
    if not query.strip():
        raise OpenAlexError("La recherche ne peut pas être vide")
    if not 1 <= limit <= MAX_RESULTS:
        raise OpenAlexError(f"La limite doit être comprise entre 1 et {MAX_RESULTS}")
    if sort not in SORTS:
        raise OpenAlexError(f"Tri inconnu : {sort}")

    filters = []
    if open_access_only:
        filters.append("is_oa:true")
    if work_type:
        filters.append(f"type:{work_type}")

    params = {
        "search.title_abstract_keywords": query.strip(),
        "sort": SORTS[sort],
        "per_page": limit,
        "select": SELECT,
    }
    if filters:
        params["filter"] = ",".join(filters)
    return f"{API_URL}?{urlencode(params)}"


def parse_work(raw: dict) -> Candidate:
    location = raw.get("best_oa_location") or {}
    access = raw.get("open_access") or {}
    names = [
        name
        for item in raw.get("authorships") or []
        if (name := _text((item.get("author") or {}).get("display_name")))
    ]
    year = raw.get("publication_year")
    citations = raw.get("cited_by_count")
    return Candidate(
        openalex_id=_text(raw.get("id")) or "",
        title=_text(raw.get("title")) or "(sans titre)",
        authors=tuple(names[:MAX_AUTHORS]),
        year=year if isinstance(year, int) else None,
        work_type=_text(raw.get("type")) or "inconnu",
        doi=_text(raw.get("doi")),
        citations=citations if isinstance(citations, int) else 0,
        oa_status=_text(access.get("oa_status")),
        license=_text(location.get("license")),
        version=_text(location.get("version")),
        pdf_url=_text(location.get("pdf_url")),
        landing_url=_text(location.get("landing_page_url"))
        or _text(access.get("oa_url")),
        author_count=len(names),
    )


def search_works(
    query: str,
    permissions: Permissions | None = None,
    policy: OfflinePolicy | None = None,
    config: AppConfig | None = None,
    *,
    work_type: str | None = None,
    open_access_only: bool = True,
    limit: int = 10,
    sort: str = "citations",
    api_key: str | None = None,
    opener: Opener | None = None,
) -> list[Candidate]:
    url = build_search_url(
        query,
        work_type=work_type,
        open_access_only=open_access_only,
        limit=limit,
        sort=sort,
    )
    key = api_key or os.environ.get(API_KEY_ENV)
    headers = {"Authorization": f"Bearer {key}"} if key else None

    page = fetch_page(
        url,
        [API_HOST],
        permissions,
        policy,
        config,
        opener=opener,
        max_bytes=MAX_RESPONSE_BYTES,
        content_types=frozenset({"application/json"}),
        accept="application/json",
        extra_headers=headers,
    )

    try:
        data = json.loads(page.text)
    except json.JSONDecodeError as exc:
        raise OpenAlexError("Réponse OpenAlex illisible") from exc

    results = data.get("results") if isinstance(data, dict) else None
    if not isinstance(results, list):
        raise OpenAlexError("Réponse OpenAlex inattendue")
    return [parse_work(item) for item in results if isinstance(item, dict)]
