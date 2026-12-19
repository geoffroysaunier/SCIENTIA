import pytest


@pytest.fixture(autouse=True)
def isolated_home(tmp_path_factory, monkeypatch):
    """Empêche tout test d'utiliser la vraie base ~/.local/share/scientia."""
    home = tmp_path_factory.mktemp("home")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("USERPROFILE", str(home))
    monkeypatch.setenv("LOCALAPPDATA", str(home / "AppData" / "Local"))


@pytest.fixture(autouse=True)
def hash_embedding_backend(monkeypatch):
    """Les tests n'utilisent jamais le vrai modèle d'embeddings."""
    monkeypatch.setenv("SCIENTIA_EMBEDDING_BACKEND", "hash")
