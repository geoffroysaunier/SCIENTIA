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

from scientia.backup.backup import restore_backup


def test_restore_backup_restores_database(config, tmp_path):
    database = tmp_path / "scientia.db"
    database.write_bytes(b"contenu initial")

    backup_path = create_backup(
        config,
        permissions=create_permissions("backup:create"),
    )

    database.write_bytes(b"contenu modifie")

    restored_path = restore_backup(
        backup_path,
        config=config,
        permissions=create_permissions("backup:restore"),
    )

    assert restored_path == database
    assert database.read_bytes() == b"contenu initial"


def test_restore_backup_requires_existing_backup(config, tmp_path):
    missing_backup = tmp_path / "backups" / "scientia-missing.db"

    with pytest.raises(FileNotFoundError):
        restore_backup(
            missing_backup,
            config=config,
            permissions=create_permissions("backup:restore"),
        )


def test_restore_backup_rejects_path_outside_backup_dir(config, tmp_path):
    outside_backup = tmp_path / "outside.db"
    outside_backup.write_bytes(b"contenu externe")

    with pytest.raises(PermissionDenied):
        restore_backup(
            outside_backup,
            config=config,
            permissions=create_permissions("backup:restore"),
        )


def test_restore_backup_requires_permission(config, tmp_path):
    database = tmp_path / "scientia.db"
    database.write_bytes(b"contenu de la base")

    backup_path = create_backup(
        config,
        permissions=create_permissions("backup:create"),
    )

    with pytest.raises(PermissionDenied):
        restore_backup(backup_path, config=config)


def _use_default_config(monkeypatch, config):
    from scientia.backup import backup as backup_module

    monkeypatch.setattr(backup_module, "default_config", lambda: config)
    return backup_module


def test_create_backup_uses_default_config_when_none(monkeypatch, config, tmp_path):
    backup_module = _use_default_config(monkeypatch, config)
    (tmp_path / "scientia.db").write_bytes(b"contenu")

    backup_path = backup_module.create_backup(
        permissions=create_permissions("backup:create"),
    )

    assert backup_path.parent == tmp_path / "backups"
    assert backup_path.read_bytes() == b"contenu"


def test_list_backups_uses_default_config_when_none(monkeypatch, config, tmp_path):
    backup_module = _use_default_config(monkeypatch, config)
    (tmp_path / "scientia.db").write_bytes(b"contenu")
    backup_path = backup_module.create_backup(
        permissions=create_permissions("backup:create"),
    )

    backups = list_backups(permissions=create_permissions("backup:read"))

    assert backups == [backup_path]


def test_restore_backup_uses_default_config_when_none(monkeypatch, config, tmp_path):
    backup_module = _use_default_config(monkeypatch, config)
    database = tmp_path / "scientia.db"
    database.write_bytes(b"contenu initial")
    backup_path = backup_module.create_backup(
        permissions=create_permissions("backup:create"),
    )
    database.write_bytes(b"contenu modifie")

    restored_path = backup_module.restore_backup(
        backup_path,
        permissions=create_permissions("backup:restore"),
    )

    assert restored_path == database
    assert database.read_bytes() == b"contenu initial"
