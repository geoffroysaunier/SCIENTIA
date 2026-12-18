import hashlib
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from pypdf import PdfReader
from pypdf.errors import PyPdfError

from scientia.acquisition.candidates import get_candidate
from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.offline import OfflinePolicy
from scientia.core.permissions import Permissions, check_permission
from scientia.web.fetch import Opener, fetch_page

PDF_CONTENT_TYPES = frozenset(
    {"application/pdf", "application/octet-stream", "binary/octet-stream"}
)
MAX_PDF_BYTES = 100_000_000
PDF_TIMEOUT = 60.0
DOWNLOAD_DIR = "acquisition_downloads"


class DownloadRefusedError(ValueError):
    pass


@dataclass(frozen=True)
class DownloadedFile:
    candidate_id: int
    path: Path
    sha256: str
    size_bytes: int
    page_count: int
    final_url: str


def download_candidate(
    candidate_id: int,
    allowed_domains: list[str],
    permissions: Permissions | None,
    policy: OfflinePolicy | None,
    config: AppConfig,
    *,
    opener: Opener | None = None,
    max_bytes: int = MAX_PDF_BYTES,
    timeout: float = PDF_TIMEOUT,
) -> DownloadedFile:
    check_permission(permissions or Permissions(), "acquisition:download")

    candidate = get_candidate(candidate_id, config)
    if candidate is None:
        raise DownloadRefusedError(f"Suggestion introuvable : {candidate_id}")
    if candidate.status != "ouvert disponible":
        raise DownloadRefusedError(
            f"Statut non téléchargeable : {candidate.status}"
        )
    if not candidate.pdf_url:
        raise DownloadRefusedError("Aucun lien PDF direct")

    page = fetch_page(
        candidate.pdf_url,
        allowed_domains,
        permissions,
        policy,
        config,
        opener=opener,
        max_bytes=max_bytes,
        timeout=timeout,
        content_types=PDF_CONTENT_TYPES,
        accept="application/pdf",
    )

    content = page.content
    if not content.startswith(b"%PDF-"):
        raise DownloadRefusedError("Le contenu reçu n'est pas un PDF")

    try:
        page_count = len(PdfReader(BytesIO(content)).pages)
    except (PyPdfError, ValueError) as exc:
        raise DownloadRefusedError(f"PDF illisible : {exc}") from exc

    digest = hashlib.sha256(content).hexdigest()
    directory = config.data_dir / DOWNLOAD_DIR
    path = directory / f"{candidate.id}-{digest[:12]}.pdf"

    connection = connect(config)

    try:
        duplicate = connection.execute(
            "SELECT 1 FROM documents WHERE file_hash = ?", (digest,)
        ).fetchone()
        if duplicate:
            raise DownloadRefusedError("Ce document est déjà dans la bibliothèque")

        directory.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
        connection.execute(
            "UPDATE acquisition_candidates SET status = 'téléchargé', "
            "local_path = ?, sha256 = ?, size_bytes = ?, page_count = ?, "
            "downloaded_at = CURRENT_TIMESTAMP WHERE id = ?",
            (str(path), digest, len(content), page_count, candidate.id),
        )
        connection.commit()
    finally:
        connection.close()

    return DownloadedFile(
        candidate_id=candidate.id,
        path=path,
        sha256=digest,
        size_bytes=len(content),
        page_count=page_count,
        final_url=page.final_url,
    )
