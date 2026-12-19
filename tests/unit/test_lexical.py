import pytest

from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import create_permissions
from scientia.ingest.indexing import index_document_text
from scientia.search.lexical import build_match_query, fuse_rankings, lexical_rank
from scientia.search.semantic import search_chunks


@pytest.fixture
def config(tmp_path, monkeypatch):
    monkeypatch.setenv("SCIENTIA_EMBEDDING_BACKEND", "hash")
    return AppConfig(data_dir=tmp_path)


def _document(config):
    connection = connect(config)

    try:
        cursor = connection.execute(
            "INSERT INTO documents (title, file_path, file_hash, file_type) "
            "VALUES ('t', 'd.pdf', 'h', 'pdf')"
        )
        connection.commit()
        return int(cursor.lastrowid)
    finally:
        connection.close()


def _chunk(config, document_id, index, text, model="m"):
    connection = connect(config)

    try:
        cursor = connection.execute(
            "INSERT INTO document_chunks "
            "(document_id, chunk_index, text, embedding, embedding_model) "
            "VALUES (?, ?, ?, '[0.1]', ?)",
            (document_id, index, text, model),
        )
        connection.commit()
        return int(cursor.lastrowid)
    finally:
        connection.close()


def test_match_query_keeps_long_distinct_tokens():
    assert build_match_query("Qu'est-ce que l'égalité de Jarzynski ?") == '"égalité" OR "jarzynski"'
    assert build_match_query("a bc de") is None


def test_rrf_favours_items_present_in_both_rankings():
    scores = fuse_rankings([[1, 2, 3], [3, 4]])

    assert max(scores, key=scores.get) == 3
    assert scores[1] > scores[4]


def test_lexical_rank_orders_by_bm25_and_ignores_accents(config):
    document = _document(config)
    weak = _chunk(config, document, 0, "une mention egalite isolée dans un long texte " * 3)
    strong = _chunk(config, document, 1, "égalité égalité égalité")
    connection = connect(config)

    try:
        assert lexical_rank(connection, "égalité", "m")[0] == strong
        assert set(lexical_rank(connection, "égalité", "m")) == {weak, strong}
    finally:
        connection.close()


def test_lexical_rank_filters_by_model_and_follows_deletions(config):
    document = _document(config)
    kept = _chunk(config, document, 0, "entropie relative", model="m")
    _chunk(config, document, 0, "entropie relative", model="autre")
    connection = connect(config)

    try:
        assert lexical_rank(connection, "entropie", "m") == [kept]
        connection.execute("DELETE FROM document_chunks WHERE id = ?", (kept,))
        connection.commit()
        assert lexical_rank(connection, "entropie", "m") == []
    finally:
        connection.close()


def test_hybrid_search_promotes_the_lexical_match(config):
    document = _document(config)
    text = ("mot " * 200) + " zyxwvut " + ("mot " * 200)
    index_document_text(
        document,
        text,
        config=config,
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    results = search_chunks(
        "zyxwvut",
        config=config,
        permissions=create_permissions("ingest:search", "ingest:embed"),
        limit=1,
    )

    assert "zyxwvut" in results[0].text


def test_rrf_weights_scale_each_ranking():
    scores = fuse_rankings([[1], [2]], weights=[1.0, 0.5])

    assert scores[1] > scores[2]
