import pytest
from pypdf import PdfWriter

from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.extract import extract_pdf_text


@pytest.fixture
def pdf_file(tmp_path):
    file = tmp_path / "cours.pdf"

    writer = PdfWriter()
    writer.add_blank_page(width=210, height=297)

    with file.open("wb") as stream:
        writer.write(stream)

    return file


def test_extract_pdf_text_returns_page_count(pdf_file):
    result = extract_pdf_text(
        pdf_file,
        permissions=create_permissions("ingest:extract"),
    )

    assert result.file_path == pdf_file
    assert result.page_count == 1
    assert result.text == ""


def test_extract_pdf_text_rejects_non_pdf_file(tmp_path):
    file = tmp_path / "notes.txt"
    file.write_bytes(b"contenu texte")

    with pytest.raises(ValueError):
        extract_pdf_text(
            file,
            permissions=create_permissions("ingest:extract"),
        )


def test_extract_pdf_text_requires_existing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        extract_pdf_text(
            tmp_path / "inexistant.pdf",
            permissions=create_permissions("ingest:extract"),
        )


def test_extract_pdf_text_requires_permission(pdf_file):
    with pytest.raises(PermissionDenied):
        extract_pdf_text(pdf_file)
