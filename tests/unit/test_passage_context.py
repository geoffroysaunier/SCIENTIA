import pytest

from scientia.chat.context import build_passage, merge_overlapping
from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import create_permissions
from scientia.ingest.indexing import index_document_text
from scientia.library.documents import import_document
from scientia.search.semantic import ChunkSearchResult

LONG_TEXT = " ".join(
    f"Phrase numero {number} sur la thermodynamique quantique et les fluctuations."
    for number in range(40)
)


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def _index(config, tmp_path, name, content, text):
    file = tmp_path / name
    file.write_bytes(content)

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    index_document_text(
        document.id,
        text,
        config=config,
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    return document


def _chunks(config, document_id):
    connection = connect(config)

    try:
        return connection.execute(
            """
            SELECT id, chunk_index, text
            FROM document_chunks
            WHERE document_id = ?
            ORDER BY chunk_index
            """,
            (document_id,),
        ).fetchall()
    finally:
        connection.close()


def _result(row, document_id):
    return ChunkSearchResult(
        chunk_id=row[0],
        document_id=document_id,
        chunk_index=row[1],
        text=row[2],
        score=0.9,
    )


def test_passage_joins_previous_and_next_chunks(config, tmp_path):
    document = _index(config, tmp_path, "a.pdf", b"a", LONG_TEXT)
    rows = _chunks(config, document.id)

    assert len(rows) >= 3

    passage = build_passage(_result(rows[1], document.id), config=config)

    assert passage.text.startswith(rows[0][2])
    assert passage.text.endswith(rows[2][2])


def test_passage_has_no_previous_chunk_at_document_start(config, tmp_path):
    document = _index(config, tmp_path, "a.pdf", b"a", LONG_TEXT)
    rows = _chunks(config, document.id)

    passage = build_passage(_result(rows[0], document.id), config=config)

    assert passage.text.startswith(rows[0][2])
    assert passage.text.endswith(rows[1][2])


def test_passage_window_zero_returns_only_the_chunk(config, tmp_path):
    document = _index(config, tmp_path, "a.pdf", b"a", LONG_TEXT)
    rows = _chunks(config, document.id)

    passage = build_passage(_result(rows[2], document.id), config=config, window=0)

    assert passage.text == rows[2][2]


def test_passage_never_mixes_documents(config, tmp_path):
    first = _index(config, tmp_path, "a.pdf", b"a", LONG_TEXT)
    second = _index(config, tmp_path, "b.pdf", b"b", LONG_TEXT.replace("Phrase", "Autre"))
    rows = _chunks(config, first.id)

    passage = build_passage(_result(rows[1], first.id), config=config)

    assert "Autre" not in passage.text
    assert second.id != first.id


def test_merge_overlapping_removes_shared_text():
    first = "Le travail moyen est borné par la variation d'énergie libre"
    second = "variation d'énergie libre et par l'entropie relative."

    assert merge_overlapping([first, second]) == (
        "Le travail moyen est borné par la variation d'énergie libre "
        "et par l'entropie relative."
    )


def test_merge_without_overlap_joins_with_newline():
    assert merge_overlapping(["Premier bloc.", "Second bloc."]) == (
        "Premier bloc.\nSecond bloc."
    )


def test_merge_handles_single_and_empty_lists():
    assert merge_overlapping(["Seul."]) == "Seul."
    assert merge_overlapping([]) == ""


def test_passage_lists_the_ids_of_the_chunks_it_contains(config, tmp_path):
    document = _index(config, tmp_path, "a.pdf", b"a", LONG_TEXT)
    rows = _chunks(config, document.id)

    middle = build_passage(_result(rows[1], document.id), config=config)
    alone = build_passage(_result(rows[2], document.id), config=config, window=0)

    assert middle.chunk_ids == [row[0] for row in rows[0:3]]
    assert alone.chunk_ids == [rows[2][0]]
