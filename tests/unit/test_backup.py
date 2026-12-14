import sqlite3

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
    _write_database(database, "contenu initial")

    backup_path = create_backup(
        config,
        permissions=create_permissions("backup:create"),
    )

    _write_database(database, "contenu modifie")

    restored_path = restore_backup(
        backup_path,
        config=config,
        permissions=create_permissions("backup:restore"),
    )

    assert restored_path == database
    assert _read_value(database) == "contenu initial"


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
    _write_database(database, "contenu initial")
    backup_path = backup_module.create_backup(
        permissions=create_permissions("backup:create"),
    )
    _write_database(database, "contenu modifie")

    restored_path = backup_module.restore_backup(
        backup_path,
        permissions=create_permissions("backup:restore"),
    )

    assert restored_path == database
    assert _read_value(database) == "contenu initial"


def _write_database(path, value):
    connection = sqlite3.connect(path)
    try:
        connection.execute("DROP TABLE IF EXISTS notes")
        connection.execute("CREATE TABLE notes (value TEXT)")
        connection.execute("INSERT INTO notes VALUES (?)", (value,))
        connection.commit()
    finally:
        connection.close()


def _read_value(path):
    connection = sqlite3.connect(path)
    try:
        return connection.execute("SELECT value FROM notes").fetchone()[0]
    finally:
        connection.close()


def _backup_module():
    from scientia.backup import backup as backup_module

    return backup_module


def test_restore_backup_rejects_corrupted_backup(config, tmp_path):
    database = tmp_path / "scientia.db"
    _write_database(database, "contenu initial")
    backup_dir = tmp_path / "backups"
    backup_dir.mkdir()
    corrupted = backup_dir / "scientia-corrompu.db"
    corrupted.write_bytes(b"pas une base sqlite" * 20)

    with pytest.raises(ValueError):
        _backup_module().restore_backup(
            corrupted,
            config=config,
            permissions=create_permissions("backup:restore"),
        )

    assert _read_value(database) == "contenu initial"
    assert not list(backup_dir.glob("scientia-pre-restore-*.db"))


def test_restore_backup_keeps_safety_copy_of_current_database(config, tmp_path):
    module = _backup_module()
    database = tmp_path / "scientia.db"
    _write_database(database, "contenu initial")
    backup_path = module.create_backup(
        config,
        permissions=create_permissions("backup:create"),
    )
    _write_database(database, "contenu modifie")

    module.restore_backup(
        backup_path,
        config=config,
        permissions=create_permissions("backup:restore"),
    )

    copies = list((tmp_path / "backups").glob("scientia-pre-restore-*.db"))
    assert len(copies) == 1
    assert _read_value(copies[0]) == "contenu modifie"
    assert _read_value(database) == "contenu initial"
