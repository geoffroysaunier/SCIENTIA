import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.embeddings import EMBEDDING_DIMENSION
from scientia.ingest.indexing import index_document_text, list_document_chunks
from scientia.library.documents import import_document


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_index_document_text_stores_chunks_and_embeddings(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    chunks = index_document_text(
        document.id,
        "Premiere partie du cours. Deuxieme partie du cours.",
        config=config,
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    assert len(chunks) == 1
    assert chunks[0].document_id == document.id
    assert chunks[0].chunk_index == 0
    assert len(chunks[0].embedding) == EMBEDDING_DIMENSION

    stored = list_document_chunks(document.id, config=config)

    assert len(stored) == 1
    assert stored[0].text == chunks[0].text
    assert stored[0].embedding == chunks[0].embedding


def test_index_document_text_replaces_previous_chunks(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    permissions=create_permissions("ingest:index", "ingest:embed")

    index_document_text(
        document.id,
        "Premiere version du texte.",
        config=config,
        permissions=permissions,
    )

    chunks = index_document_text(
        document.id,
        "Nouvelle version du texte.",
        config=config,
        permissions=permissions,
    )

    stored = list_document_chunks(document.id, config=config)

    assert len(chunks) == 1
    assert len(stored) == 1
    assert stored[0].text == "Nouvelle version du texte."


def test_index_document_text_requires_existing_document(config):
    with pytest.raises(ValueError):
        index_document_text(
            999,
            "Texte à indexer",
            config=config,
            permissions=create_permissions("ingest:index"),
        )


def test_index_document_text_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(PermissionDenied):
        index_document_text(
            document.id,
            "Texte à indexer",
            config=config,
        )
