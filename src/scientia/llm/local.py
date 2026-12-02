import sqlite3
from dataclasses import dataclass
from pathlib import Path

from scientia.core.database import connect
from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class LocalModel:
    name: str
    model_path: Path


def ensure_local_models_table(
    connection: sqlite3.Connection,
) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS local_models (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            model_path TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()


def register_local_model(
    name: str,
    model_path: Path,
    config=None,
    permissions: Permissions | None = None,
) -> LocalModel:
    check_permission(permissions or Permissions(), "llm:manage")

    if not name.strip():
        raise ValueError("Le nom du modèle ne peut pas être vide")

    model_path = Path(model_path)

    if not model_path.is_file():
        raise FileNotFoundError(
            f"Fichier de modèle introuvable : {model_path}"
        )

    connection = connect(config)

    try:
        ensure_local_models_table(connection)

        connection.execute(
            """
            INSERT INTO local_models (name, model_path)
            VALUES (?, ?)
            """,
            (name, str(model_path)),
        )
        connection.commit()

        return LocalModel(
            name=name,
            model_path=model_path,
        )
    finally:
        connection.close()


def is_local_model_available(
    model: LocalModel,
    permissions: Permissions | None = None,
) -> bool:
    check_permission(permissions or Permissions(), "llm:use")

    return model.model_path.is_file()


def list_local_models(
    config=None,
    permissions: Permissions | None = None,
) -> list[LocalModel]:
    check_permission(permissions or Permissions(), "llm:read")

    connection = connect(config)

    try:
        ensure_local_models_table(connection)

        rows = connection.execute(
            """
            SELECT name, model_path
            FROM local_models
            ORDER BY name ASC
            """
        ).fetchall()

        return [
            LocalModel(
                name=row[0],
                model_path=Path(row[1]),
            )
            for row in rows
        ]
    finally:
        connection.close()
