from io import BytesIO

import pytest
from pypdf import PdfWriter

from scientia.acquisition.candidates import (
    list_candidates,
    refresh_availability,
    save_candidates,
)
from scientia.acquisition.stage import (
    STAGED_STATUS,
    StageRefusedError,
    stage_candidate,
)
from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import create_permissions
from scientia.library.documents import import_document
from scientia.web.openalex import Candidate

PERMS = create_permissions(
    "acquisition:suggest", "library:import", "ingest:write"
)


def _pdf_bytes():
    writer = PdfWriter()
    writer.add_blank_page(width=72, height=72)
    buffer = BytesIO()
    writer.write(buffer)
    return buffer.getvalue()


def _candidate():
    return Candidate(
        openalex_id="https://openalex.org/W1",
        title="Open Paper",
        authors=("Auteur Un",),
        year=2020,
        work_type="article",
        doi="https://doi.org/10.1/open",
        citations=10,
        oa_status="green",
        license=None,
        version="acceptedVersion",
        pdf_url="https://repo.example.org/a.pdf",
        landing_url=None,
    )


def _suggested(tmp_path):
    config = AppConfig(data_dir=tmp_path, offline_only=False)
    save_candidates([_candidate()], config, PERMS)
    refresh_availability(config, PERMS)
    return config


def _downloaded(tmp_path):
    config = _suggested(tmp_path)
    path = tmp_path / "a.pdf"
    path.write_bytes(_pdf_bytes())
    _execute(
        config,
        "UPDATE acquisition_candidates SET status = 'téléchargé', "
        "local_path = ? WHERE id = 1",
        (str(path),),
    )
    return config, path


def _execute(config, sql, params=()):
    connection = connect(config)
    try:
        connection.execute(sql, params)
        connection.commit()
    finally:
        connection.close()


def _one(config, sql, params=()):
    connection = connect(config)
    try:
        return connection.execute(sql, params).fetchone()
    finally:
        connection.close()


def test_stage_imports_queues_and_traces_source(tmp_path):
    config, path = _downloaded(tmp_path)

    result = stage_candidate(1, config, PERMS)

    title, file_path = _one(
        config,
        "SELECT title, file_path FROM documents WHERE id = ?",
        (result.document_id,),
    )
    assert title == "Open Paper"
    assert file_path == str(path)
    assert _one(
        config,
        "SELECT document_id FROM ingestion_queue WHERE id = ?",
        (result.queue_id,),
    ) == (result.document_id,)
    detail = _one(
        config,
        "SELECT detail FROM document_history "
        "WHERE document_id = ? AND event_type = 'acquis'",
        (result.document_id,),
    )[0]
    assert "10.1/open" in detail
    assert "repo.example.org/a.pdf" in detail
    assert _one(
        config, "SELECT status FROM acquisition_candidates WHERE id = 1"
    ) == (STAGED_STATUS,)


def test_stage_refuses_unknown_candidate(tmp_path):
    config = _suggested(tmp_path)

    with pytest.raises(StageRefusedError, match="introuvable"):
        stage_candidate(99, config, PERMS)


def test_stage_refuses_candidate_not_downloaded(tmp_path):
    config = _suggested(tmp_path)

    with pytest.raises(StageRefusedError, match="Statut"):
        stage_candidate(1, config, PERMS)


def test_stage_refuses_missing_file(tmp_path):
    config, path = _downloaded(tmp_path)
    path.unlink()

    with pytest.raises(StageRefusedError, match="Fichier"):
        stage_candidate(1, config, PERMS)


def test_stage_refuses_document_already_in_library(tmp_path):
    config, path = _downloaded(tmp_path)
    import_document(path, config=config, permissions=PERMS)

    with pytest.raises(StageRefusedError, match="déjà importé"):
        stage_candidate(1, config, PERMS)

    assert _one(
        config, "SELECT status FROM acquisition_candidates WHERE id = 1"
    ) == ("téléchargé",)


def test_staged_candidates_can_be_listed_by_status(tmp_path):
    config, _ = _downloaded(tmp_path)
    stage_candidate(1, config, PERMS)

    staged = list_candidates(status=STAGED_STATUS, config=config)

    assert [candidate.id for candidate in staged] == [1]
