import pytest

from scientia.core.config import AppConfig
from scientia.core.offline import NetworkDisabledError, OfflinePolicy
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.web.fetch import FetchRefusedError, validate_fetch_request

ALLOWED = ["who.int"]
PERMS = create_permissions("web:fetch")


@pytest.fixture
def online(tmp_path):
    return (
        OfflinePolicy(offline_only=False),
        AppConfig(data_dir=tmp_path, offline_only=False),
    )


def test_validate_accepts_allowed_https_url(online):
    policy, config = online

    request = validate_fetch_request(
        "https://www.who.int/health-topics", ALLOWED, PERMS, policy, config
    )

    assert request.url == "https://www.who.int/health-topics"
    assert request.hostname == "www.who.int"


def test_validate_requires_fetch_permission(online):
    policy, config = online

    with pytest.raises(PermissionDenied):
        validate_fetch_request(
            "https://who.int/page", ALLOWED, None, policy, config
        )


def test_search_permission_does_not_allow_fetch(online):
    policy, config = online

    with pytest.raises(PermissionDenied):
        validate_fetch_request(
            "https://who.int/page",
            ALLOWED,
            create_permissions("web:search"),
            policy,
            config,
        )


@pytest.mark.parametrize(
    "url",
    [
        "http://who.int/page",
        "https://exemple.org/page",
        "https://user:pw@who.int/page",
        "https://notwho.int/page",
        "who.int/page",
    ],
)
def test_validate_refuses_unsafe_urls(online, url):
    policy, config = online

    with pytest.raises(FetchRefusedError):
        validate_fetch_request(url, ALLOWED, PERMS, policy, config)


def test_validate_refuses_in_offline_mode(tmp_path):
    with pytest.raises(NetworkDisabledError):
        validate_fetch_request(
            "https://who.int/page",
            ALLOWED,
            PERMS,
            OfflinePolicy(offline_only=True),
            AppConfig(data_dir=tmp_path, offline_only=True),
        )
