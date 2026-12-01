import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.library.import_errors import (
    list_import_errors,
    record_import_error,
)


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_record_import_error_creates_error_entry(config):
    error = record_import_error(
        "/tmp/document-inexistant.pdf",
        "fichier_introuvable",
        "Le fichier demandé n'existe pas.",
        config=config,
        permissions=create_permissions("library:import"),
    )

    assert error.id == 1
    assert error.file_path == "/tmp/document-inexistant.pdf"
    assert error.error_type == "fichier_introuvable"
    assert error.message == "Le fichier demandé n'existe pas."


def test_list_import_errors_returns_recorded_errors(config):
    permissions = create_permissions("library:import")

    record_import_error(
        "/tmp/document-inexistant.pdf",
        "fichier_introuvable",
        "Le fichier demandé n'existe pas.",
        config=config,
        permissions=permissions,
    )
    record_import_error(
        "/tmp/document-duplique.pdf",
        "doublon",
        "Le document a déjà été importé.",
        config=config,
        permissions=permissions,
    )

    errors = list_import_errors(config)

    assert len(errors) == 2
    assert errors[0].error_type == "doublon"
    assert errors[1].error_type == "fichier_introuvable"


def test_record_import_error_requires_permission(config):
    with pytest.raises(PermissionDenied):
        record_import_error(
            "/tmp/document-inexistant.pdf",
            "fichier_introuvable",
            "Le fichier demandé n'existe pas.",
            config=config,
        )
