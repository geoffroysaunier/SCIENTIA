import io
import json
from email.message import Message
from urllib.parse import parse_qs, urlparse

import pytest

from scientia.core.config import AppConfig
from scientia.core.offline import NetworkDisabledError, OfflinePolicy
from scientia.core.permissions import create_permissions
from scientia.web.openalex import (
    MAX_AUTHORS,
    OpenAlexError,
    build_search_url,
    parse_work,
    search_works,
)

PERMS = create_permissions("web:fetch")

BOOK = {
    "id": "https://openalex.org/W4245587674",
    "doi": "https://doi.org/10.7551/mitpress/8179.001.0001",
    "title": "Engineering a Safer World",
    "publication_year": 2012,
    "type": "book",
    "cited_by_count": 3024,
    "open_access": {
        "is_oa": True,
        "oa_status": "hybrid",
        "oa_url": "https://doi.org/10.7551/mitpress/8179.001.0001",
    },
    "best_oa_location": {
        "landing_page_url": "https://doi.org/10.7551/mitpress/8179.001.0001",
        "pdf_url": None,
        "license": "cc-by-nc-nd",
    },
    "authorships": [
        {"author": {"display_name": "Nancy Leveson"}},
        {"author": {"display_name": None}},
    ],
}


class FakeResponse:
    def __init__(self, body, content_type, url):
        self._body = io.BytesIO(body)
        self._url = url
        self.headers = Message()
        self.headers["Content-Type"] = content_type

    def geturl(self):
        return self._url

    def read(self, amt=-1):
        return self._body.read(amt)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return None


class JsonOpener:
    def __init__(self, payload, content_type="application/json"):
        self.body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        self.content_type = content_type
        self.requests = []

    def open(self, fullurl, data=None, timeout=None):
        self.requests.append(fullurl)
        return FakeResponse(self.body, self.content_type, fullurl.full_url)


@pytest.fixture
def online(tmp_path):
    return (
        OfflinePolicy(offline_only=False),
        AppConfig(data_dir=tmp_path, offline_only=False),
    )


def test_build_search_url_uses_title_abstract_keywords():
    url = build_search_url("thermodynamics", work_type="book", limit=5)
    query = parse_qs(urlparse(url).query)

    assert urlparse(url).netloc == "api.openalex.org"
    assert query["search.title_abstract_keywords"] == ["thermodynamics"]
    assert "search" not in query
    assert query["filter"] == ["is_oa:true,type:book"]
    assert query["sort"] == ["cited_by_count:desc"]
    assert query["per_page"] == ["5"]


def test_build_search_url_can_include_closed_works():
    query = parse_qs(urlparse(build_search_url("x", open_access_only=False)).query)

    assert "filter" not in query


@pytest.mark.parametrize("query, limit", [("  ", 10), ("x", 0), ("x", 26)])
def test_build_search_url_rejects_invalid_arguments(query, limit):
    with pytest.raises(OpenAlexError):
        build_search_url(query, limit=limit)


def test_parse_work_keeps_landing_page_when_pdf_is_missing():
    candidate = parse_work(BOOK)

    assert candidate.title == "Engineering a Safer World"
    assert candidate.authors == ("Nancy Leveson",)
    assert candidate.year == 2012
    assert candidate.work_type == "book"
    assert candidate.citations == 3024
    assert candidate.oa_status == "hybrid"
    assert candidate.license == "cc-by-nc-nd"
    assert candidate.pdf_url is None
    assert candidate.landing_url == BOOK["best_oa_location"]["landing_page_url"]


def test_parse_work_tolerates_missing_fields():
    candidate = parse_work({})

    assert candidate.title == "(sans titre)"
    assert candidate.authors == ()
    assert candidate.year is None
    assert candidate.citations == 0
    assert candidate.pdf_url is None
    assert candidate.landing_url is None


def test_search_works_returns_candidates(online):
    policy, config = online
    opener = JsonOpener({"results": [BOOK, "invalide"]})

    found = search_works("safety", PERMS, policy, config, opener=opener)

    assert [c.title for c in found] == ["Engineering a Safer World"]
    assert opener.requests[0].get_header("Authorization") is None


def test_search_works_sends_api_key_as_bearer_header(online):
    policy, config = online
    opener = JsonOpener({"results": []})

    search_works("safety", PERMS, policy, config, api_key="k1", opener=opener)

    assert opener.requests[0].get_header("Authorization") == "Bearer k1"


def test_search_works_reads_api_key_from_environment(online, monkeypatch):
    policy, config = online
    monkeypatch.setenv("OPENALEX_API_KEY", "env-key")
    opener = JsonOpener({"results": []})

    search_works("safety", PERMS, policy, config, opener=opener)

    assert opener.requests[0].get_header("Authorization") == "Bearer env-key"


@pytest.mark.parametrize("payload", [b"pas du json", {"autre": 1}])
def test_search_works_rejects_unexpected_responses(online, payload):
    policy, config = online

    with pytest.raises(OpenAlexError):
        search_works("x", PERMS, policy, config, opener=JsonOpener(payload))


def test_search_works_never_connects_in_offline_mode(tmp_path):
    opener = JsonOpener({"results": []})

    with pytest.raises(NetworkDisabledError):
        search_works(
            "x",
            PERMS,
            OfflinePolicy(offline_only=True),
            AppConfig(data_dir=tmp_path, offline_only=True),
            opener=opener,
        )

    assert opener.requests == []

def test_parse_work_exposes_version_and_pdf_host():
    raw = {
        **BOOK,
        "best_oa_location": {
            "pdf_url": "https://eprints.lancs.ac.uk/a.pdf",
            "version": "acceptedVersion",
        },
    }

    candidate = parse_work(raw)

    assert candidate.version == "acceptedVersion"
    assert candidate.pdf_host == "eprints.lancs.ac.uk"
    assert parse_work(BOOK).pdf_host is None

def test_build_search_url_sorts_by_citations_by_default():
    assert "sort=cited_by_count%3Adesc" in build_search_url("coral")


def test_build_search_url_can_sort_by_relevance():
    assert "sort=relevance_score%3Adesc" in build_search_url("coral", sort="relevance")


def test_build_search_url_rejects_unknown_sort():
    with pytest.raises(OpenAlexError):
        build_search_url("coral", sort="date")


def test_parse_work_keeps_total_author_count():
    raw = {
        **BOOK,
        "authorships": [
            {"author": {"display_name": f"Auteur {i}"}} for i in range(8)
        ],
    }

    candidate = parse_work(raw)

    assert len(candidate.authors) == MAX_AUTHORS
    assert candidate.author_count == 8
