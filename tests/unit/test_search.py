import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.indexing import index_document_text
from scientia.ingest.search import search_chunks
from scientia.library.documents import import_document


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


@pytest.fixture
def indexed_document(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    index_document_text(
        document.id,
        "Texte sur la photosynthese des plantes.",
        config=config,
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    return document


def test_search_chunks_returns_ranked_results(config, indexed_document):
    results = search_chunks(
        "photosynthese des plantes",
        config=config,
        permissions=create_permissions("ingest:search", "ingest:embed"),
    )

    assert len(results) == 1
    assert results[0].document_id == indexed_document.id
    assert results[0].chunk_index == 0
    assert -1.0 <= results[0].score <= 1.0


def test_search_chunks_limits_results(config, indexed_document):
    results = search_chunks(
        "photosynthese des plantes",
        config=config,
        permissions=create_permissions("ingest:search", "ingest:embed"),
        limit=1,
    )

    assert len(results) == 1


def test_search_chunks_rejects_empty_query(config):
    with pytest.raises(ValueError):
        search_chunks(
            "   ",
            config=config,
            permissions=create_permissions("ingest:search", "ingest:embed"),
        )


def test_search_chunks_requires_permission(config, indexed_document):
    with pytest.raises(PermissionDenied):
        search_chunks(
            "photosynthese des plantes",
            config=config,
        )
