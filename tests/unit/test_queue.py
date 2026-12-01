import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.queue import (
    add_document_to_queue,
    list_queue,
    remove_queue_item,
    validate_queue_item,
)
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

from scientia.ingest.queue import validate_queue_item
from scientia.library.documents import get_document_history


def test_validate_queue_item_accepts_document(config, tmp_path):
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

    validated = validate_queue_item(
        item.id,
        "validé",
        config=config,
        permissions=create_permissions("ingest:validate"),
    )

    assert validated.status == "validé"

    history = get_document_history(document.id, config=config)
    event_types = [event.event_type for event in history]

    assert "ingestion validé" in event_types


def test_validate_queue_item_rejects_document(config, tmp_path):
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

    rejected = validate_queue_item(
        item.id,
        "rejeté",
        config=config,
        permissions=create_permissions("ingest:validate"),
    )

    assert rejected.status == "rejeté"


def test_validate_queue_item_rejects_invalid_decision(config, tmp_path):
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

    with pytest.raises(ValueError):
        validate_queue_item(
            item.id,
            "peut-être",
            config=config,
            permissions=create_permissions("ingest:validate"),
        )


def test_validate_queue_item_requires_permission(config, tmp_path):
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

    with pytest.raises(PermissionDenied):
        validate_queue_item(
            item.id,
            "validé",
            config=config,
        )

def test_list_queue_filters_by_status(config, tmp_path):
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

    first_item = add_document_to_queue(
        first_document.id,
        config=config,
        permissions=queue_permissions,
    )
    second_item = add_document_to_queue(
        second_document.id,
        config=config,
        permissions=queue_permissions,
    )

    validate_queue_item(
        first_item.id,
        "validé",
        config=config,
        permissions=create_permissions("ingest:validate"),
    )

    pending = list_queue(config, status="en_attente")
    validated = list_queue(config, status="validé")
    all_items = list_queue(config)

    assert [item.id for item in pending] == [second_item.id]
    assert [item.id for item in validated] == [first_item.id]
    assert len(all_items) == 2


def test_list_queue_returns_empty_list_for_unknown_status(config):
    assert list_queue(config, status="inconnu") == []


def test_remove_queue_item_removes_document_from_queue(config, tmp_path):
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

    removed = remove_queue_item(
        item.id,
        config=config,
        permissions=create_permissions("ingest:write"),
    )

    assert removed.id == item.id
    assert list_queue(config=config) == []


def test_remove_queue_item_rejects_unknown_item(config):
    with pytest.raises(ValueError):
        remove_queue_item(
            999,
            config=config,
            permissions=create_permissions("ingest:write"),
        )


def test_remove_queue_item_requires_permission(config):
    with pytest.raises(PermissionDenied):
        remove_queue_item(1, config=config)
