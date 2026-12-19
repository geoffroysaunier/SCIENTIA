import pytest

from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import create_permissions
from scientia.ingest.embeddings import HASH_MODEL_NAME
from scientia.ingest.indexing import index_document_text
from scientia.library.documents import import_document
from scientia.search.semantic import search_chunks

PERMISSIONS = create_permissions("ingest:index", "ingest:embed", "ingest:search")


@pytest.fixture
def indexed_document(tmp_path):
    config = AppConfig(data_dir=tmp_path)
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )
    index_document_text(
        document.id,
        "Premiere partie du cours. Deuxieme partie du cours.",
        config=config,
        permissions=PERMISSIONS,
    )

    return config


def _stored_models(config):
    connection = connect(config)

    try:
        rows = connection.execute("SELECT DISTINCT embedding_model FROM document_chunks")
        return [row[0] for row in rows.fetchall()]
    finally:
        connection.close()


def test_indexing_records_embedding_model(indexed_document):
    assert _stored_models(indexed_document) == [HASH_MODEL_NAME]


def test_search_finds_chunks_of_current_model(indexed_document):
    results = search_chunks("cours", config=indexed_document, permissions=PERMISSIONS)

    assert len(results) == 1


def test_search_ignores_chunks_of_other_models(indexed_document):
    connection = connect(indexed_document)

    try:
        connection.execute("UPDATE document_chunks SET embedding_model = 'autre-modele'")
        connection.commit()
    finally:
        connection.close()

    results = search_chunks("cours", config=indexed_document, permissions=PERMISSIONS)

    assert results == []
