import pytest

from scientia.citations.citations import create_citation
from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.library.documents import import_document


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


@pytest.fixture
def document(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    return import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )


def test_create_citation_without_page(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    assert citation.document_id == document.id
    assert citation.page is None
    assert citation.text == f"{document.title}."


def test_create_citation_with_page(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=12,
    )

    assert citation.page == 12
    assert citation.text == f"{document.title}, p. 12."

def test_create_citation_rejects_invalid_page(config, document):
    with pytest.raises(ValueError):
        create_citation(
            document.id,
            config=config,
            permissions=create_permissions("citations:create"),
            page=0,
        )


def test_create_citation_requires_permission(config, document):
    with pytest.raises(PermissionDenied):
        create_citation(document.id, config=config)
