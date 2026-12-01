import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.library.preview import prepare_pdf_preview


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_prepare_pdf_preview_returns_pdf_metadata(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"%PDF-1.7\ncontenu de test")

    preview = prepare_pdf_preview(
        file,
        config=config,
        permissions=create_permissions("library:read"),
    )

    assert preview.file_path == file
    assert preview.size_bytes == file.stat().st_size


def test_prepare_pdf_preview_rejects_non_pdf_file(config, tmp_path):
    file = tmp_path / "notes.txt"
    file.write_bytes(b"contenu texte")

    with pytest.raises(ValueError):
        prepare_pdf_preview(
            file,
            config=config,
            permissions=create_permissions("library:read"),
        )


def test_prepare_pdf_preview_requires_existing_file(config, tmp_path):
    with pytest.raises(FileNotFoundError):
        prepare_pdf_preview(
            tmp_path / "inexistant.pdf",
            config=config,
            permissions=create_permissions("library:read"),
        )


def test_prepare_pdf_preview_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"%PDF-1.7\ncontenu de test")

    with pytest.raises(PermissionDenied):
        prepare_pdf_preview(file, config=config)
