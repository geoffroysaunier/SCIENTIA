import pytest

from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.library.drop_import import import_dropped_paths


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_import_dropped_paths_imports_files_and_directories(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    directory = tmp_path / "documents"
    directory.mkdir()

    first = directory / "cours_1.pdf"
    second = directory / "cours_2.pdf"

    first.write_bytes(b"premier cours")
    second.write_bytes(b"deuxieme cours")

    result = import_dropped_paths(
        [file, directory],
        config=config,
        permissions=create_permissions("library:import"),
    )

    assert len(result.imported) == 3
    assert result.skipped == []
    assert result.errors == []


def test_import_dropped_paths_skips_duplicates_and_reports_missing_paths(
    config,
    tmp_path,
):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    duplicate = tmp_path / "cours_copie.pdf"
    duplicate.write_bytes(b"contenu du cours")

    permissions = create_permissions("library:import")

    first_result = import_dropped_paths(
        [file],
        config=config,
        permissions=permissions,
    )

    assert len(first_result.imported) == 1

    second_result = import_dropped_paths(
        [duplicate, tmp_path / "inexistant.pdf"],
        config=config,
        permissions=permissions,
    )

    assert len(second_result.skipped) == 1
    assert second_result.errors == [
        {
            "path": str(tmp_path / "inexistant.pdf"),
            "error": "Chemin introuvable",
        }
    ]


def test_import_dropped_paths_requires_permission(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    with pytest.raises(PermissionDenied):
        import_dropped_paths([file], config=config)
