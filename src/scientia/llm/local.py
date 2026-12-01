from dataclasses import dataclass
from pathlib import Path

from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class LocalModel:
    name: str
    model_path: Path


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

    return LocalModel(
        name=name,
        model_path=model_path,
    )


def is_local_model_available(
    model: LocalModel,
    permissions: Permissions | None = None,
) -> bool:
    check_permission(permissions or Permissions(), "llm:use")

    return model.model_path.is_file()
