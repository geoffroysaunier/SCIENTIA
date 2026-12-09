import pytest

from scientia.citations.citations import (
    count_citations,
    create_citation,
    delete_citation,
    get_citation,
    list_citations,
    update_citation,
)
from scientia.core.config import AppConfig
from scientia.core.database import connect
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

def test_create_citation_persists_citation(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    connection = connect(config)

    try:
        row = connection.execute(
            """
            SELECT id, document_id, text, page
            FROM citations
            WHERE id = ?
            """,
            (citation.id,),
        ).fetchone()
    finally:
        connection.close()

    assert row == (
        citation.id,
        document.id,
        citation.text,
        citation.page,
    )

from scientia.citations.citations import export_citations_bibtex


def test_export_citations_bibtex_creates_entry(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    bibtex = export_citations_bibtex(
        [citation],
        permissions=create_permissions("citations:export"),
    )

    assert bibtex.startswith("@misc{citation1,")
    assert f"title = {{{document.title}}}" in bibtex
    assert f"note = {{Document SCIENTIA #{document.id}}}" in bibtex
    assert bibtex.endswith("}\n")


def test_export_citations_bibtex_rejects_empty_list():
    with pytest.raises(ValueError):
        export_citations_bibtex(
            [],
            permissions=create_permissions("citations:export"),
        )


def test_export_citations_bibtex_requires_permission(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    with pytest.raises(PermissionDenied):
        export_citations_bibtex([citation])


def test_list_citations_returns_created_citations(config, document):
    first = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    second = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=12,
    )

    citations = list_citations(
        config=config,
        permissions=create_permissions("citations:read"),
    )

    assert citations == [first, second]


def test_list_citations_requires_permission(config):
    with pytest.raises(PermissionDenied):
        list_citations(config=config)

def test_delete_citation_removes_citation(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    delete_citation(
        citation.id,
        config=config,
        permissions=create_permissions("citations:delete"),
    )

    citations = list_citations(
        config=config,
        permissions=create_permissions("citations:read"),
    )

    assert citations == []


def test_delete_citation_rejects_unknown_citation(config):
    with pytest.raises(ValueError):
        delete_citation(
            999,
            config=config,
            permissions=create_permissions("citations:delete"),
        )


def test_delete_citation_requires_permission(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    with pytest.raises(PermissionDenied):
        delete_citation(citation.id, config=config)

def test_get_citation_returns_created_citation(config, document):
    created = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=12,
    )

    citation = get_citation(
        created.id,
        config=config,
        permissions=create_permissions("citations:read"),
    )

    assert citation == created


def test_get_citation_rejects_unknown_citation(config):
    with pytest.raises(ValueError):
        get_citation(
            999,
            config=config,
            permissions=create_permissions("citations:read"),
        )


def test_get_citation_requires_permission(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    with pytest.raises(PermissionDenied):
        get_citation(citation.id, config=config)

def test_update_citation_changes_page(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=3,
    )

    updated = update_citation(
        citation.id,
        config=config,
        permissions=create_permissions("citations:update"),
        page=7,
    )

    assert updated.page == 7

    stored = get_citation(
        citation.id,
        config=config,
        permissions=create_permissions("citations:read"),
    )

    assert stored.page == 7


def test_update_citation_without_page_keeps_existing_page(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=3,
    )

    updated = update_citation(
        citation.id,
        config=config,
        permissions=create_permissions("citations:update"),
    )

    assert updated.page == 3


def test_update_citation_rejects_invalid_page(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    with pytest.raises(ValueError):
        update_citation(
            citation.id,
            config=config,
            permissions=create_permissions("citations:update"),
            page=0,
        )


def test_update_citation_rejects_unknown_citation(config):
    with pytest.raises(ValueError):
        update_citation(
            999,
            config=config,
            permissions=create_permissions("citations:update"),
            page=2,
        )


def test_update_citation_requires_permission(config, document):
    citation = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    with pytest.raises(PermissionDenied):
        update_citation(citation.id, config=config, page=2)

def test_list_citations_filters_by_document(config, document):
    other_path = document.file_path.parent / "article.pdf"
    other_path.write_bytes(b"contenu de l'article")

    other = import_document(
        other_path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    first = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=2,
    )

    create_citation(
        other.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=7,
    )

    citations = list_citations(
        config=config,
        permissions=create_permissions("citations:read"),
        document_id=document.id,
    )

    assert citations == [first]


def test_list_citations_without_filter_returns_all(config, document):
    other_path = document.file_path.parent / "article.pdf"
    other_path.write_bytes(b"contenu de l'article")

    other = import_document(
        other_path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    first = create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=2,
    )

    second = create_citation(
        other.id,
        config=config,
        permissions=create_permissions("citations:create"),
        page=7,
    )

    citations = list_citations(
        config=config,
        permissions=create_permissions("citations:read"),
    )

    assert citations == [first, second]

def test_list_citations_filters_by_query(config, document):
    create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    other_path = document.file_path.parent / "article.pdf"
    other_path.write_bytes(b"contenu de l'article")

    other = import_document(
        other_path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    create_citation(
        other.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    citations = list_citations(
        config=config,
        permissions=create_permissions("citations:read"),
        query="article",
    )

    assert len(citations) == 1
    assert citations[0].document_id == other.id


def test_list_citations_combines_document_and_query_filters(config, document):
    create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    other_path = document.file_path.parent / "article.pdf"
    other_path.write_bytes(b"contenu de l'article")

    other = import_document(
        other_path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    create_citation(
        other.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    citations = list_citations(
        config=config,
        permissions=create_permissions("citations:read"),
        document_id=document.id,
        query="cours",
    )

    assert len(citations) == 1
    assert citations[0].document_id == document.id

def test_count_citations_returns_total(config, document):
    other_path = document.file_path.parent / "article.pdf"
    other_path.write_bytes(b"contenu de l'article")

    other = import_document(
        other_path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    create_citation(
        other.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    total = count_citations(
        config=config,
        permissions=create_permissions("citations:read"),
    )

    assert total == 2


def test_count_citations_applies_filters(config, document):
    other_path = document.file_path.parent / "article.pdf"
    other_path.write_bytes(b"contenu de l'article")

    other = import_document(
        other_path,
        config=config,
        permissions=create_permissions("library:import"),
    )

    create_citation(
        document.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    create_citation(
        other.id,
        config=config,
        permissions=create_permissions("citations:create"),
    )

    total = count_citations(
        config=config,
        permissions=create_permissions("citations:read"),
        document_id=document.id,
        query="cours",
    )

    assert total == 1


def test_count_citations_requires_permission(config):
    with pytest.raises(PermissionDenied):
        count_citations(config=config)
