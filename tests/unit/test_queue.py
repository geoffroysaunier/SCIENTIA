import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.queue import add_document_to_queue, list_queue
from scientia.library.documents import import_document


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_add_document_to_queue_creates_pending_item(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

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

    assert item.id == 1
    assert item.document_id == document.id
    assert item.status == "en_attente"


def test_add_document_to_queue_rejects_duplicate(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    permissions = create_permissions("ingest:write")

    add_document_to_queue(
        document.id,
        config=config,
        permissions=permissions,
    )

    with pytest.raises(ValueError):
        add_document_to_queue(
            document.id,
            config=config,
            permissions=permissions,
        )


def test_add_document_to_queue_requires_existing_document(config):
    with pytest.raises(ValueError):
        add_document_to_queue(
            999,
            config=config,
            permissions=create_permissions("ingest:write"),
        )


def test_add_document_to_queue_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(PermissionDenied):
        add_document_to_queue(document.id, config=config)


def test_list_queue_returns_queued_documents(config, tmp_path):
    permissions = create_permissions("library:import")

    first = tmp_path / "cours_1.pdf"
    second = tmp_path / "cours_2.pdf"

    first.write_bytes(b"premier cours")
    second.write_bytes(b"deuxieme cours")

    first_document = import_document(
        first,
        config=config,
        permissions=permissions,
    )
    second_document = import_document(
        second,
        config=config,
        permissions=permissions,
    )

    queue_permissions = create_permissions("ingest:write")

    add_document_to_queue(
        first_document.id,
        config=config,
        permissions=queue_permissions,
    )
    add_document_to_queue(
        second_document.id,
        config=config,
        permissions=queue_permissions,
    )

    items = list_queue(config)

    assert len(items) == 2
    assert [item.document_id for item in items] == [
        first_document.id,
        second_document.id,
    ]
