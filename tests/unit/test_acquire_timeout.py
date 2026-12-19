import argparse
from pathlib import Path

import pytest

from scientia.acquisition.download import PDF_TIMEOUT, DownloadRefusedError
from scientia.cli import main as cli


def _run(monkeypatch, tmp_path: Path, **extra) -> dict:
    captured: dict = {}

    def fake_download(*args, **kwargs):
        captured.update(kwargs)
        raise DownloadRefusedError("refus de test")

    monkeypatch.setattr(cli, "download_candidate", fake_download)
    namespace = argparse.Namespace(
        id=1,
        allow_domain=["example.org"],
        online=False,
        data_dir=tmp_path,
        **extra,
    )

    assert cli._run_acquire_download(namespace) == 1

    return captured


def test_explicit_timeout_is_forwarded(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path, timeout=5.0)["timeout"] == 5.0


def test_default_timeout_is_the_download_default(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path, timeout=None)["timeout"] == PDF_TIMEOUT


def test_missing_timeout_attribute_keeps_the_default(monkeypatch, tmp_path):
    assert _run(monkeypatch, tmp_path)["timeout"] == PDF_TIMEOUT


@pytest.mark.parametrize("value", ["0", "-3", "abc", "nan", "inf"])
def test_invalid_timeout_is_rejected(value):
    with pytest.raises(argparse.ArgumentTypeError):
        cli._positive_float(value)


def test_valid_timeout_is_parsed():
    assert cli._positive_float("12.5") == 12.5
