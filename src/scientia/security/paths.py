from pathlib import Path

from scientia.core.permissions import Permissions, check_permission


def is_path_inside(base_path: str | Path, candidate_path: str | Path) -> bool:
    base = Path(base_path).resolve()
    candidate = Path(candidate_path).resolve()

    try:
        candidate.relative_to(base)
    except ValueError:
        return False

    return True


def safe_join(
    base_path: str | Path,
    relative_path: str,
    permissions: Permissions | None = None,
) -> Path:
    check_permission(permissions or Permissions(), "files:read")

    if not relative_path.strip():
        raise ValueError("Le chemin relatif ne peut pas être vide")

    base = Path(base_path).resolve()
    candidate = base / relative_path

    if not is_path_inside(base, candidate):
        raise ValueError(
            "Le chemin demandé sort du répertoire autorisé"
        )

    return candidate
