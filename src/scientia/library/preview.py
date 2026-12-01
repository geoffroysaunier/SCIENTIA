from dataclasses import dataclass
from pathlib import Path

from scientia.core.permissions import Permissions, check_permission


@dataclass(frozen=True)
class PdfPreview:
    file_path: Path
    size_bytes: int


def prepare_pdf_preview(
    file_path: Path,
    config=None,
    permissions: Permissions | None = None,
) -> PdfPreview:
    check_permission(permissions or Permissions(), "library:read")

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError(
            f"Le fichier n'est pas un PDF : {file_path.name}"
        )

    return PdfPreview(
        file_path=file_path,
        size_bytes=file_path.stat().st_size,
    )
