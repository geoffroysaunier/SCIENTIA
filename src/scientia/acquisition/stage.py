from dataclasses import dataclass
from pathlib import Path

from scientia.core.database import connect
from scientia.core.permissions import Permissions
from scientia.ingest.queue import add_document_to_queue
from scientia.library.documents import (
    DuplicateDocumentError,
    import_document,
    record_document_event,
)

STAGED_STATUS = "en salle d'attente"


class StageRefusedError(ValueError):
    pass


@dataclass(frozen=True)
class StagedCandidate:
    candidate_id: int
    document_id: int
    queue_id: int


def stage_candidate(
    candidate_id: int,
    config=None,
    permissions: Permissions | None = None,
) -> StagedCandidate:
    connection = connect(config)

    try:
        row = connection.execute(
            "SELECT title, doi, pdf_url, landing_url, status, local_path "
            "FROM acquisition_candidates WHERE id = ?",
            (candidate_id,),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        raise StageRefusedError(f"Suggestion introuvable : {candidate_id}")

    title, doi, pdf_url, landing_url, status, local_path = row

    if status != "téléchargé":
        raise StageRefusedError(f"Statut non transmissible : {status}")
    if not local_path or not Path(local_path).is_file():
        raise StageRefusedError("Fichier téléchargé introuvable")

    try:
        document = import_document(
            Path(local_path), title=title, config=config, permissions=permissions
        )
    except DuplicateDocumentError as exc:
        raise StageRefusedError(str(exc)) from exc

    item = add_document_to_queue(document.id, config, permissions)

    source = " ; ".join(
        part for part in (f"DOI {doi}" if doi else None, pdf_url or landing_url) if part
    )
    connection = connect(config)

    try:
        record_document_event(
            connection,
            document.id,
            "acquis",
            f"Suggestion {candidate_id} : {source}",
        )
        connection.execute(
            "UPDATE acquisition_candidates SET status = ? WHERE id = ?",
            (STAGED_STATUS, candidate_id),
        )
        connection.commit()
    finally:
        connection.close()

    return StagedCandidate(
        candidate_id=candidate_id, document_id=document.id, queue_id=item.id
    )
