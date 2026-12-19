from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader

from scientia.core.permissions import Permissions, check_permission
from scientia.ingest.normalize import normalize_text


@dataclass(frozen=True)
class PdfText:
    file_path: Path
    page_count: int
    text: str


def extract_pdf_text(
    file_path: Path,
    permissions: Permissions | None = None,
) -> PdfText:
    check_permission(permissions or Permissions(), "ingest:extract")

    file_path = Path(file_path)

    if not file_path.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {file_path}")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError(
            f"Le fichier n'est pas un PDF : {file_path.name}"
        )

    reader = PdfReader(file_path)

    text = normalize_text(
        "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )
    )

    return PdfText(
        file_path=file_path,
        page_count=len(reader.pages),
        text=text,
    )
