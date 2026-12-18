from pathlib import Path

import pytest

from scientia.acquisition.download import DownloadedFile, DownloadRefusedError
from scientia.cli import main as cli
from scientia.cli.main import main, requests_online


def _file(pages=12):
    return DownloadedFile(
        candidate_id=1,
        path=Path("/tmp/x.pdf"),
        sha256="abc",
        size_bytes=1234,
        page_count=pages,
        final_url="https://repo.example.org/a.pdf",
    )


ARGS = [
    "acquire", "download", "1",
    "--allow-domain", "repo.example.org", "--online",
]


def test_acquire_download_prints_result(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "download_candidate", lambda *a, **k: _file())

    code = main(["--data-dir", str(tmp_path), *ARGS])

    out = capsys.readouterr().out
    assert code == 0
    assert "Téléchargé : /tmp/x.pdf" in out
    assert "12 pages" in out
    assert "très court" not in out


def test_acquire_download_warns_about_short_pdf(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "download_candidate", lambda *a, **k: _file(pages=3))

    main(["--data-dir", str(tmp_path), *ARGS])

    assert "très court" in capsys.readouterr().out


def test_acquire_download_passes_arguments(tmp_path, monkeypatch):
    seen = {}

    def fake(candidate_id, allowed_domains, permissions, policy, config, **kwargs):
        seen.update(
            id=candidate_id,
            domains=allowed_domains,
            permissions=permissions.allowed,
            offline=policy.offline_only,
        )
        return _file()

    monkeypatch.setattr(cli, "download_candidate", fake)

    main(
        [
            "--data-dir", str(tmp_path),
            "acquire", "download", "7",
            "--allow-domain", "a.org", "--allow-domain", "b.org", "--online",
        ]
    )

    assert seen["id"] == 7
    assert seen["domains"] == ["a.org", "b.org"]
    assert seen["permissions"] == {"web:fetch", "acquisition:download"}
    assert seen["offline"] is False


def test_acquire_download_reports_errors(tmp_path, monkeypatch, capsys):
    def failing(*args, **kwargs):
        raise DownloadRefusedError("Le contenu reçu n'est pas un PDF")

    monkeypatch.setattr(cli, "download_candidate", failing)

    code = main(["--data-dir", str(tmp_path), *ARGS])

    assert code == 1
    assert "pas un PDF" in capsys.readouterr().err


def test_requests_online_for_acquire_download():
    assert requests_online(ARGS) is True
    assert requests_online(ARGS[:-1]) is False
    assert requests_online(["acquire", "list"]) is False


def test_acquire_download_requires_allowed_domain(tmp_path):
    with pytest.raises(SystemExit):
        main(["--data-dir", str(tmp_path), "acquire", "download", "1", "--online"])
