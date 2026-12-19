import io
from types import SimpleNamespace

import pytest

from scientia.chat.context import build_passage
from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import create_permissions
from scientia.ingest.embeddings import HASH_MODEL_NAME
from scientia.ingest.reindex import (
    REINDEX_PERMISSIONS,
    purge_other_models,
    reindex_stale_documents,
    stale_document_ids,
)
from scientia.search.semantic import ChunkSearchResult, search_chunks

TEXT = "mot " * 200


@pytest.fixture(autouse=True)
def hash_backend(monkeypatch):
    monkeypatch.setenv("SCIENTIA_EMBEDDING_BACKEND", "hash")
    monkeypatch.setattr(
        "scientia.ingest.reindex.extract_pdf_text",
        lambda path, permissions=None: SimpleNamespace(text=TEXT),
    )


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def _add_document(config, name="doc.pdf", file_type="pdf"):
    connection = connect(config)

    try:
        cursor = connection.execute(
            "INSERT INTO documents (title, file_path, file_hash, file_type) "
            "VALUES (?, ?, ?, ?)",
            ("titre", name, f"hash-{name}", file_type),
        )
        connection.commit()
        return int(cursor.lastrowid)
    finally:
        connection.close()


def _add_chunk(config, document_id, model, index=0, text="texte"):
    connection = connect(config)

    try:
        cursor = connection.execute(
            "INSERT INTO document_chunks "
            "(document_id, chunk_index, text, embedding, embedding_model) "
            "VALUES (?, ?, ?, ?, ?)",
            (document_id, index, text, "[0.5, 0.5]", model),
        )
        connection.commit()
        return int(cursor.lastrowid)
    finally:
        connection.close()


def _models(config, document_id):
    connection = connect(config)

    try:
        rows = connection.execute(
            "SELECT DISTINCT embedding_model FROM document_chunks WHERE document_id = ?",
            (document_id,),
        ).fetchall()
        return {row[0] for row in rows}
    finally:
        connection.close()


def test_stale_detection(config):
    stale = _add_document(config, "a.pdf")
    current = _add_document(config, "b.pdf")
    empty = _add_document(config, "c.pdf")
    _add_chunk(config, stale, "other-model")
    _add_chunk(config, current, HASH_MODEL_NAME)

    assert stale_document_ids(config) == [stale]
    assert empty not in stale_document_ids(config)


def test_reindex_keeps_the_other_model_index(config):
    document = _add_document(config)
    _add_chunk(config, document, "other-model")
    stream = io.StringIO()

    done = reindex_stale_documents(
        config,
        create_permissions(*REINDEX_PERMISSIONS),
        stream,
    )

    assert done == 1
    assert _models(config, document) == {"other-model", HASH_MODEL_NAME}
    assert f"Réindexation de 1 document(s) pour le modèle {HASH_MODEL_NAME}" in stream.getvalue()
    assert stale_document_ids(config) == []


def test_reindex_without_permissions_only_warns(config):
    document = _add_document(config)
    _add_chunk(config, document, "other-model")
    stream = io.StringIO()

    done = reindex_stale_documents(config, create_permissions("ingest:search"), stream)

    assert done == 0
    assert "permissions manquantes" in stream.getvalue()
    assert _models(config, document) == {"other-model"}


def test_reindex_continues_after_a_failure(config, monkeypatch):
    document = _add_document(config)
    _add_chunk(config, document, "other-model")

    def broken(path, permissions=None):
        raise ValueError("PDF illisible")

    monkeypatch.setattr("scientia.ingest.reindex.extract_pdf_text", broken)
    stream = io.StringIO()

    done = reindex_stale_documents(config, create_permissions(*REINDEX_PERMISSIONS), stream)

    assert done == 0
    assert "non réindexé : PDF illisible" in stream.getvalue()


def test_purge_keeps_the_only_index_of_a_document(config):
    covered = _add_document(config, "a.pdf")
    alone = _add_document(config, "b.pdf")
    _add_chunk(config, covered, "other-model")
    _add_chunk(config, covered, HASH_MODEL_NAME)
    _add_chunk(config, alone, "other-model")

    assert purge_other_models(config) == 1
    assert _models(config, covered) == {HASH_MODEL_NAME}
    assert _models(config, alone) == {"other-model"}


def test_passage_ignores_the_other_model_chunks(config):
    document = _add_document(config)
    _add_chunk(config, document, "other-model", 0, "ancien zero")
    _add_chunk(config, document, "other-model", 1, "ancien un")
    current = [
        _add_chunk(config, document, HASH_MODEL_NAME, 0, "alpha"),
        _add_chunk(config, document, HASH_MODEL_NAME, 1, "beta"),
    ]
    result = ChunkSearchResult(
        chunk_id=current[0],
        document_id=document,
        chunk_index=0,
        text="alpha",
        score=1.0,
    )

    assert build_passage(result, config=config).chunk_ids == current


def test_search_triggers_the_reindexation(config, capsys):
    document = _add_document(config)
    _add_chunk(config, document, "other-model")

    results = search_chunks(
        "mot",
        config=config,
        permissions=create_permissions("ingest:search", *REINDEX_PERMISSIONS),
    )

    assert results
    assert "Réindexation de 1 document(s)" in capsys.readouterr().err
