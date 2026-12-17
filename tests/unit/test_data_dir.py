from pathlib import Path

from scientia.core.config import default_data_dir


def test_linux_keeps_existing_location():
    assert default_data_dir("linux") == Path.home() / ".local/share/scientia"


def test_macos_uses_application_support():
    expected = Path.home() / "Library/Application Support/scientia"
    assert default_data_dir("darwin") == expected


def test_windows_uses_localappdata(monkeypatch, tmp_path):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    assert default_data_dir("win32") == tmp_path / "scientia"


def test_windows_falls_back_without_localappdata(monkeypatch):
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    expected = Path.home() / "AppData/Local" / "scientia"
    assert default_data_dir("win32") == expected
