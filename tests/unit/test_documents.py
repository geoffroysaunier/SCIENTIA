import pytest

from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.library.documents import (
    compute_file_hash,
    import_document,
    list_documents,
)


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_compute_file_hash_is_stable(tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu de test")

    first = compute_file_hash(file)
    second = compute_file_hash(file)

    assert first == second
    assert len(first) == 64


def test_import_document_creates_database_entry(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        title="Cours de mécanique",
        config=config,
        permissions=create_permissions("library:import"),
    )

    assert document.id == 1
    assert document.title == "Cours de mécanique"
    assert document.file_type == "pdf"
    assert document.status == "deposé"


def test_import_document_detects_duplicate(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(ValueError):
        import_document(
            file,
            config=config,
            permissions=create_permissions("library:import"),
        )


def test_import_document_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    with pytest.raises(PermissionDenied):
        import_document(file, config=config)


def test_list_documents_returns_imported_documents(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    import_document(
        file,
        title="Cours de mécanique",
        config=config,
        permissions=create_permissions("library:import"),
    )

    documents = list_documents(config)

    assert len(documents) == 1
    assert documents[0].title == "Cours de mécanique"
