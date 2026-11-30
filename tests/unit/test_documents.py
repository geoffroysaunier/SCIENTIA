import pytest

from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.library.documents import (
    compute_file_hash,
    import_document,
    list_documents,
)


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_compute_file_hash_is_stable(tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu de test")

    first = compute_file_hash(file)
    second = compute_file_hash(file)

    assert first == second
    assert len(first) == 64


def test_import_document_creates_database_entry(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        title="Cours de mécanique",
        config=config,
        permissions=create_permissions("library:import"),
    )

    assert document.id == 1
    assert document.title == "Cours de mécanique"
    assert document.file_type == "pdf"
    assert document.status == "deposé"


def test_import_document_detects_duplicate(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(ValueError):
        import_document(
            file,
            config=config,
            permissions=create_permissions("library:import"),
        )


def test_import_document_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    with pytest.raises(PermissionDenied):
        import_document(file, config=config)


def test_list_documents_returns_imported_documents(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    import_document(
        file,
        title="Cours de mécanique",
        config=config,
        permissions=create_permissions("library:import"),
    )

    documents = list_documents(config)

    assert len(documents) == 1
    assert documents[0].title == "Cours de mécanique"

from scientia.library.documents import import_directory, import_documents


def test_import_documents_imports_multiple_files_and_skips_duplicates(
    config,
    tmp_path,
):
    first = tmp_path / "cours_1.pdf"
    second = tmp_path / "cours_2.pdf"
    duplicate = tmp_path / "cours_1_copy.pdf"

    first.write_bytes(b"premier cours")
    second.write_bytes(b"deuxieme cours")
    duplicate.write_bytes(b"premier cours")

    permissions = create_permissions("library:import")

    result = import_documents(
        [first, second, duplicate],
        config=config,
        permissions=permissions,
    )

    assert len(result.imported) == 2
    assert len(result.skipped) == 1
    assert result.skipped[0] == duplicate
    assert list_documents(config)[0].title == "cours_1"


def test_import_directory_imports_all_files(config, tmp_path):
    directory = tmp_path / "documents"
    directory.mkdir()

    (directory / "cours_1.pdf").write_bytes(b"premier cours")
    (directory / "cours_2.pdf").write_bytes(b"deuxieme cours")

    result = import_directory(
        directory,
        config=config,
        permissions=create_permissions("library:import"),
    )

    assert len(result.imported) == 2
    assert result.skipped == []
    assert len(list_documents(config)) == 2


def test_import_directory_requires_existing_directory(config, tmp_path):
    with pytest.raises(NotADirectoryError):
        import_directory(
            tmp_path / "inexistant",
            config=config,
            permissions=create_permissions("library:import"),
        )
from scientia.library.documents import archive_document, delete_document


def test_archive_document_changes_status(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    archived = archive_document(
        document.id,
        config=config,
        permissions=create_permissions("library:archive"),
    )

    assert archived.status == "archivé"


def test_archive_document_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(PermissionDenied):
        archive_document(document.id, config=config)


def test_delete_document_removes_database_entry(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    delete_document(
        document.id,
        config=config,
        permissions=create_permissions("library:delete"),
    )

    assert list_documents(config) == []


def test_delete_document_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(PermissionDenied):
        delete_document(document.id, config=config)

from scientia.library.documents import get_document_history


def test_import_document_records_history(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    history = get_document_history(document.id, config=config)

    assert len(history) == 1
    assert history[0].event_type == "importé"
    assert history[0].document_id == document.id


def test_archive_document_records_history(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    archive_document(
        document.id,
        config=config,
        permissions=create_permissions("library:archive"),
    )

    history = get_document_history(document.id, config=config)
    event_types = [event.event_type for event in history]

    assert event_types == ["importé", "archivé"]


def test_delete_document_preserves_history(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    delete_document(
        document.id,
        config=config,
        permissions=create_permissions("library:delete"),
    )

    history = get_document_history(document.id, config=config)
    event_types = [event.event_type for event in history]

    assert event_types == ["importé", "supprimé"]
from scientia.library.documents import (
    add_document_version,
    list_document_versions,
)


def test_add_document_version_creates_incrementing_versions(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    version_1 = add_document_version(
        document.id,
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    updated = tmp_path / "cours_v2.pdf"
    updated.write_bytes(b"contenu du cours mis a jour")

    version_2 = add_document_version(
        document.id,
        updated,
        config=config,
        permissions=create_permissions("library:import"),
    )

    versions = list_document_versions(document.id, config=config)

    assert version_1.version_number == 1
    assert version_2.version_number == 2
    assert len(versions) == 2
    assert versions[0].file_hash != versions[1].file_hash


def test_add_document_version_requires_existing_file(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(FileNotFoundError):
        add_document_version(
            document.id,
            tmp_path / "inexistant.pdf",
            config=config,
            permissions=create_permissions("library:import"),
        )


def test_add_document_version_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    with pytest.raises(PermissionDenied):
        add_document_version(document.id, file, config=config)

from scientia.library.documents import search_documents


def test_search_documents_filters_by_query(config, tmp_path):
    permissions = create_permissions("library:import")

    mechanics = tmp_path / "mecanique.pdf"
    chemistry = tmp_path / "chimie.pdf"

    mechanics.write_bytes(b"contenu mecanique")
    chemistry.write_bytes(b"contenu chimie")

    import_document(
        mechanics,
        title="Cours de mécanique",
        config=config,
        permissions=permissions,
    )
    import_document(
        chemistry,
        title="Cours de chimie",
        config=config,
        permissions=permissions,
    )

    results = search_documents(
        "mécanique",
        config=config,
    )

    assert len(results) == 1
    assert results[0].title == "Cours de mécanique"


def test_search_documents_filters_by_file_type_and_status(config, tmp_path):
    permissions = create_permissions("library:import")

    pdf = tmp_path / "cours.pdf"
    text = tmp_path / "notes.txt"

    pdf.write_bytes(b"contenu pdf")
    text.write_bytes(b"contenu texte")

    document = import_document(
        pdf,
        config=config,
        permissions=permissions,
    )
    import_document(
        text,
        config=config,
        permissions=permissions,
    )

    archive_document(
        document.id,
        config=config,
        permissions=create_permissions("library:archive"),
    )

    results = search_documents(
        file_type="pdf",
        status="archivé",
        config=config,
    )

    assert len(results) == 1
    assert results[0].file_type == "pdf"
    assert results[0].status == "archivé"


def test_search_documents_returns_all_documents_without_filters(config, tmp_path):
    permissions = create_permissions("library:import")

    first = tmp_path / "cours_1.pdf"
    second = tmp_path / "cours_2.pdf"

    first.write_bytes(b"premier cours")
    second.write_bytes(b"deuxieme cours")

    import_document(
        first,
        config=config,
        permissions=permissions,
    )
    import_document(
        second,
        config=config,
        permissions=permissions,
    )

    results = search_documents(config=config)

    assert len(results) == 2
