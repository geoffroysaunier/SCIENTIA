import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

from scientia.core.config import AppConfig, default_config
from scientia.core.permissions import PermissionDenied, Permissions, check_permission


def create_backup(
    config: AppConfig | None = None,
    permissions: Permissions | None = None,
) -> Path:
    check_permission(permissions or Permissions(), "backup:create")

    if config is None:
        config = default_config()

    database_path = Path(config.data_dir) / "scientia.db"

    if not database_path.is_file():
        raise FileNotFoundError(
            f"Base de données introuvable : {database_path}"
        )

    backup_dir = Path(config.data_dir) / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    backup_path = backup_dir / f"scientia-{timestamp}.db"

    shutil.copy2(database_path, backup_path)

    return backup_path


def list_backups(
    config: AppConfig | None = None,
    permissions: Permissions | None = None,
) -> list[Path]:
    check_permission(permissions or Permissions(), "backup:read")

    if config is None:
        config = default_config()

    backup_dir = Path(config.data_dir) / "backups"

    if not backup_dir.is_dir():
        return []

    return sorted(
        (
            path
            for path in backup_dir.glob("scientia-*.db")
            if path.is_file()
        ),
        key=lambda path: path.name,
    )

def _check_backup_integrity(backup_path: Path) -> None:
    connection = sqlite3.connect(f"{backup_path.resolve().as_uri()}?mode=ro", uri=True)

    try:
        result = connection.execute("PRAGMA integrity_check").fetchall()
    except sqlite3.DatabaseError as error:
        raise ValueError(f"Sauvegarde invalide : {backup_path}") from error
    finally:
        connection.close()

    if result != [("ok",)]:
        raise ValueError(f"Sauvegarde corrompue : {backup_path}")


def restore_backup(
    backup_path: Path,
    config: AppConfig | None = None,
    permissions: Permissions | None = None,
) -> Path:
    check_permission(permissions or Permissions(), "backup:restore")

    if config is None:
        config = default_config()

    backup_path = Path(backup_path)
    database_path = Path(config.data_dir) / "scientia.db"
    backup_dir = Path(config.data_dir) / "backups"

    if not backup_path.is_file():
        raise FileNotFoundError(
            f"Sauvegarde introuvable : {backup_path}"
        )

    try:
        backup_path.resolve().relative_to(backup_dir.resolve())
    except ValueError as error:
        raise PermissionDenied(
            "La sauvegarde doit appartenir au dossier de sauvegardes"
        ) from error

    _check_backup_integrity(backup_path)

    if database_path.is_file():
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        shutil.copy2(
            database_path,
            backup_dir / f"scientia-pre-restore-{stamp}.db",
        )

    shutil.copy2(backup_path, database_path)

    return database_path
