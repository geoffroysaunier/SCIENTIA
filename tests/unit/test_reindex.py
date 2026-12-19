import pytest
from pypdf import PdfWriter

from scientia.core.config import AppConfig
from scientia.core.permissions import create_permissions
from scientia.ingest.pipeline import process_queue_item, reindex_queue_item
from scientia.ingest.queue import add_document_to_queue
from scientia.library.documents import import_document

PERMISSIONS = create_permissions(
    "ingest:process", "ingest:extract", "ingest:index", "ingest:embed"
)


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


@pytest.fixture
def queued_item(config, tmp_path):
    path = tmp_path / "cours.pdf"
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)

    with path.open("wb") as file:
        writer.write(file)

    document = import_document(
        path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    return add_document_to_queue(
        document.id,
        config=config,
        permissions=create_permissions("ingest:write"),
    )


def test_reindex_rejects_item_not_yet_indexed(config, queued_item):
    with pytest.raises(ValueError, match="non indexé"):
        reindex_queue_item(queued_item.id, config=config, permissions=PERMISSIONS)


def test_reindex_reprocesses_indexed_item(config, queued_item):
    process_queue_item(queued_item.id, config=config, permissions=PERMISSIONS)

    result = reindex_queue_item(queued_item.id, config=config, permissions=PERMISSIONS)

    assert result["item_id"] == queued_item.id
    assert result["status"] == "indexé"
