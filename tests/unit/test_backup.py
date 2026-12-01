import pytest

from scientia.backup.backup import create_backup, list_backups
from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_create_backup_copies_database(config, tmp_path):
    database = tmp_path / "scientia.db"
    database.write_bytes(b"contenu de la base")

    backup_path = create_backup(
        config,
        permissions=create_permissions("backup:create"),
    )

    assert backup_path.exists()
    assert backup_path.parent == tmp_path / "backups"
    assert backup_path.name.startswith("scientia-")
    assert backup_path.read_bytes() == database.read_bytes()


def test_create_backup_requires_existing_database(config):
    with pytest.raises(FileNotFoundError):
        create_backup(
            config,
            permissions=create_permissions("backup:create"),
        )


def test_list_backups_returns_created_backups(config, tmp_path):
    database = tmp_path / "scientia.db"
    database.write_bytes(b"contenu de la base")

    create_backup(
        config,
        permissions=create_permissions("backup:create"),
    )

    backups = list_backups(
        config,
        permissions=create_permissions("backup:read"),
    )

    assert len(backups) == 1
    assert backups[0].name.startswith("scientia-")


def test_create_backup_requires_permission(config, tmp_path):
    database = tmp_path / "scientia.db"
    database.write_bytes(b"contenu de la base")

    with pytest.raises(PermissionDenied):
        create_backup(config)
