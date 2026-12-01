import pytest
from pypdf import PdfWriter

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.pipeline import process_queue_item
from scientia.ingest.queue import add_document_to_queue
from scientia.library.documents import import_document


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


@pytest.fixture
def pdf_path(tmp_path):
    path = tmp_path / "cours.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)

    with path.open("wb") as file:
        writer.write(file)

    return path


def test_process_queue_item_indexes_validated_pdf(config, pdf_path):
    document = import_document(
        pdf_path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    item = add_document_to_queue(
        document.id,
        config=config,
        permissions=create_permissions("ingest:write"),
    )

    result = process_queue_item(
        item.id,
        config=config,
        permissions=create_permissions(
            "ingest:process",
            "ingest:extract",
            "ingest:index",
            "ingest:embed",
        ),
    )

    assert result["item_id"] == item.id
    assert result["document_id"] == document.id
    assert result["chunk_count"] == 0
    assert result["status"] == "indexé"


def test_process_queue_item_rejects_non_pdf(config, tmp_path):
    file = tmp_path / "cours.txt"
    file.write_text("Texte", encoding="utf-8")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    item = add_document_to_queue(
        document.id,
        config=config,
        permissions=create_permissions("ingest:write"),
    )

    with pytest.raises(ValueError):
        process_queue_item(
            item.id,
            config=config,
            permissions=create_permissions(
                "ingest:process",
                "ingest:extract",
                "ingest:index",
                "ingest:embed",
            ),
        )


def test_process_queue_item_rejects_unknown_item(config):
    with pytest.raises(ValueError):
        process_queue_item(
            999,
            config=config,
            permissions=create_permissions(
                "ingest:process",
                "ingest:extract",
                "ingest:index",
                "ingest:embed",
            ),
        )


def test_process_queue_item_requires_permission(config, pdf_path):
    document = import_document(
        pdf_path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    item = add_document_to_queue(
        document.id,
        config=config,
        permissions=create_permissions("ingest:write"),
    )

    with pytest.raises(PermissionDenied):
        process_queue_item(item.id, config=config)
