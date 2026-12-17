import pytest

from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.web.controlled_search import build_search_url, is_domain_allowed


def test_is_domain_allowed_accepts_allowed_domain():
    assert is_domain_allowed(
        "https://www.who.int/health-topics",
        ["who.int", "nature.com"],
    )


def test_is_domain_allowed_rejects_unknown_domain():
    assert not is_domain_allowed(
        "https://exemple.org/page",
        ["who.int", "nature.com"],
    )


def test_build_search_url_creates_controlled_request():
    request = build_search_url(
        "photosynthese",
        ["who.int", "nature.com"],
        permissions=create_permissions("web:search"),
    )

    assert request.query == "photosynthese"
    assert request.allowed_domains == ("nature.com", "who.int")
    assert request.url.startswith("https://duckduckgo.com/?q=")
    assert "site%3Awho.int" in request.url
    assert "site%3Anature.com" in request.url


def test_build_search_url_rejects_empty_query():
    with pytest.raises(ValueError):
        build_search_url(
            "   ",
            ["who.int"],
            permissions=create_permissions("web:search"),
        )


def test_build_search_url_rejects_empty_allowlist():
    with pytest.raises(ValueError):
        build_search_url(
            "photosynthese",
            [],
            permissions=create_permissions("web:search"),
        )


def test_build_search_url_requires_permission():
    with pytest.raises(PermissionDenied):
        build_search_url("photosynthese", ["who.int"])

@pytest.mark.parametrize(
    "url",
    [
        "https://who.int",
        "https://WHO.INT/page",
        "https://a.b.who.int/page",
        "https://who.int:8080/page",
    ],
)
def test_is_domain_allowed_accepts_domain_variants(url):
    assert is_domain_allowed(url, ["who.int"])


@pytest.mark.parametrize(
    "url",
    [
        "https://notwho.int/page",
        "https://who.int.evil.com/page",
        "https://evil.com/?next=who.int",
        "who.int/page",
        "/page",
        "",
    ],
)
def test_is_domain_allowed_rejects_lookalikes_and_missing_host(url):
    assert not is_domain_allowed(url, ["who.int"])


def test_is_domain_allowed_ignores_allowlist_case():
    assert is_domain_allowed("https://www.who.int/page", ["WHO.int"])


def test_is_domain_allowed_rejects_everything_with_empty_allowlist():
    assert not is_domain_allowed("https://who.int/page", [])
