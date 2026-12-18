import io
import urllib.request
from email.message import Message
from http.client import HTTPMessage, IncompleteRead

import pytest

from scientia.core.config import AppConfig
from scientia.core.offline import NetworkDisabledError, OfflinePolicy
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.web.fetch import (
    AllowedRedirectHandler,
    FetchFailedError,
    FetchRefusedError,
    fetch_page,
)

ALLOWED = ["who.int"]
PERMS = create_permissions("web:fetch")
URL = "https://www.who.int/page"


class FakeResponse:
    def __init__(
        self,
        body=b"<html>ok</html>",
        content_type="text/html; charset=utf-8",
        url=URL,
    ):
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


class FakeOpener:
    def __init__(self, response=None):
        self.response = response or FakeResponse()
        self.calls = []

    def open(self, fullurl, data=None, timeout=None):
        self.calls.append((fullurl.full_url, timeout))
        return self.response


@pytest.fixture
def online(tmp_path):
    return (
        OfflinePolicy(offline_only=False),
        AppConfig(data_dir=tmp_path, offline_only=False),
    )


def test_fetch_page_returns_text(online):
    policy, config = online
    opener = FakeOpener()

    page = fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)

    assert page.text == "<html>ok</html>"
    assert page.url == URL
    assert page.final_url == URL
    assert page.content_type == "text/html"
    assert opener.calls == [(URL, 10.0)]


def test_fetch_page_decodes_declared_charset(online):
    policy, config = online
    opener = FakeOpener(
        FakeResponse("é".encode("latin-1"), "text/plain; charset=latin-1")
    )

    page = fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)

    assert page.text == "é"


def test_fetch_page_never_connects_in_offline_mode(tmp_path):
    opener = FakeOpener()

    with pytest.raises(NetworkDisabledError):
        fetch_page(
            URL,
            ALLOWED,
            PERMS,
            OfflinePolicy(offline_only=True),
            AppConfig(data_dir=tmp_path, offline_only=True),
            opener=opener,
        )

    assert opener.calls == []


def test_fetch_page_never_connects_without_permission(online):
    policy, config = online
    opener = FakeOpener()

    with pytest.raises(PermissionDenied):
        fetch_page(URL, ALLOWED, None, policy, config, opener=opener)

    assert opener.calls == []


def test_fetch_page_refuses_non_text_content(online):
    policy, config = online
    opener = FakeOpener(FakeResponse(b"%PDF", "application/pdf"))

    with pytest.raises(FetchRefusedError):
        fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)


def test_fetch_page_refuses_oversized_page(online):
    policy, config = online
    opener = FakeOpener(FakeResponse(b"x" * 20))

    with pytest.raises(FetchRefusedError):
        fetch_page(
            URL, ALLOWED, PERMS, policy, config, opener=opener, max_bytes=10
        )


def test_fetch_page_refuses_final_url_outside_allowlist(online):
    policy, config = online
    opener = FakeOpener(FakeResponse(url="https://exemple.org/page"))

    with pytest.raises(FetchRefusedError):
        fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)


def test_redirect_handler_follows_allowed_domain():
    handler = AllowedRedirectHandler(ALLOWED)
    request = urllib.request.Request("https://who.int/a")

    new_request = handler.redirect_request(
        request, io.BytesIO(), 302, "Found", HTTPMessage(), "https://www.who.int/b"
    )

    assert new_request is not None
    assert new_request.full_url == "https://www.who.int/b"


@pytest.mark.parametrize(
    "newurl",
    ["https://exemple.org/b", "http://who.int/b"],
)
def test_redirect_handler_refuses_unsafe_target(newurl):
    handler = AllowedRedirectHandler(ALLOWED)
    request = urllib.request.Request("https://who.int/a")

    with pytest.raises(FetchRefusedError):
        handler.redirect_request(
            request, io.BytesIO(), 302, "Found", HTTPMessage(), newurl
        )

class FailingOpener:
    def __init__(self, error):
        self.error = error

    def open(self, fullurl, data=None, timeout=None):
        raise self.error


def _http_error(code):
    return urllib.error.HTTPError(URL, code, "erreur", Message(), None)


@pytest.mark.parametrize("code", [404, 500])
def test_fetch_page_wraps_http_error(online, code):
    policy, config = online
    opener = FailingOpener(_http_error(code))

    with pytest.raises(FetchFailedError, match=str(code)):
        fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)


def test_fetch_page_wraps_timeout(online):
    policy, config = online
    opener = FailingOpener(TimeoutError("timed out"))

    with pytest.raises(FetchFailedError, match="Délai dépassé"):
        fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)


def test_fetch_page_wraps_network_error(online):
    policy, config = online
    opener = FailingOpener(urllib.error.URLError("hôte introuvable"))

    with pytest.raises(FetchFailedError, match="Échec de la connexion"):
        fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)


def test_fetch_page_wraps_interrupted_read(online):
    policy, config = online
    opener = FailingOpener(IncompleteRead(b"abc"))

    with pytest.raises(FetchFailedError):
        fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)


def test_fetch_page_keeps_original_cause(online):
    policy, config = online
    original = TimeoutError("timed out")
    opener = FailingOpener(original)

    with pytest.raises(FetchFailedError) as excinfo:
        fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)

    assert excinfo.value.__cause__ is original


def test_fetch_page_refusals_are_not_wrapped(online):
    policy, config = online
    opener = FakeOpener(FakeResponse(content_type="application/pdf"))

    with pytest.raises(FetchRefusedError):
        fetch_page(URL, ALLOWED, PERMS, policy, config, opener=opener)


def test_fetch_page_accepts_custom_content_types_and_headers(online):
    policy, config = online
    seen = []

    class Capturing(FakeOpener):
        def open(self, fullurl, data=None, timeout=None):
            seen.append(fullurl)
            return super().open(fullurl, data, timeout)

    opener = Capturing(FakeResponse(b"{}", "application/json"))

    page = fetch_page(
        URL,
        ALLOWED,
        PERMS,
        policy,
        config,
        opener=opener,
        content_types=frozenset({"application/json"}),
        accept="application/json",
        extra_headers={"Authorization": "Bearer k"},
    )

    assert page.text == "{}"
    assert seen[0].get_header("Authorization") == "Bearer k"
    assert seen[0].get_header("Accept") == "application/json"
