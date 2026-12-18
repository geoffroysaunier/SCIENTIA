import pytest

from scientia.cli import main as cli
from scientia.cli.main import main, requests_online
from scientia.web.fetch import FetchedPage, FetchFailedError

URL = "https://www.who.int/page"
BASE = ["web", "fetch", URL, "--allow-domain", "who.int"]


def _page():
    return FetchedPage(
        url=URL,
        final_url=URL,
        content_type="text/html",
        text="contenu",
    )


def test_web_fetch_prints_text_and_summary(tmp_path, monkeypatch, capsys):
    calls = []

    def fake_fetch(url, domains, *args, **kwargs):
        calls.append((url, domains, kwargs))
        return _page()

    monkeypatch.setattr(cli, "fetch_page", fake_fetch)

    code = main(["--data-dir", str(tmp_path), *BASE, "--online"])

    out = capsys.readouterr()
    assert code == 0
    assert out.out.strip() == "contenu"
    assert "URL finale" in out.err
    assert calls[0][:2] == (URL, ["who.int"])


def test_web_fetch_is_offline_by_default(tmp_path, capsys):
    code = main(["--data-dir", str(tmp_path), *BASE])

    assert code == 1
    assert capsys.readouterr().err.startswith("Erreur")


def test_web_fetch_reports_failure(tmp_path, monkeypatch, capsys):
    def failing(*args, **kwargs):
        raise FetchFailedError("Délai dépassé")

    monkeypatch.setattr(cli, "fetch_page", failing)

    code = main(["--data-dir", str(tmp_path), *BASE, "--online"])

    assert code == 1
    assert "Délai dépassé" in capsys.readouterr().err


def test_web_fetch_requires_allowed_domain():
    with pytest.raises(SystemExit) as excinfo:
        main(["web", "fetch", URL])

    assert excinfo.value.code == 2


def test_requests_online_only_for_web_with_flag():
    assert requests_online([*BASE, "--online"]) is True
    assert requests_online(BASE) is False
    assert requests_online(["chat", "list"]) is False
