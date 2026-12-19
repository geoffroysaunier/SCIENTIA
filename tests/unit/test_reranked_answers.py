import pytest

from scientia.chat.answers import answer_question
from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import create_permissions
from scientia.ingest.indexing import index_document_text

PERMISSIONS = create_permissions(
    "chat:answer", "chat:generate", "ingest:search", "ingest:embed"
)


class FakeGeneration:
    name = "fake"

    def __init__(self):
        self.users = []

    def generate(self, system, user, max_tokens=400):
        self.users.append(user)
        return "Réponse."


class AvoidingReranker:
    name = "fake"

    def __init__(self):
        self.closed = 0

    def score(self, query, documents):
        return [0.0 if "zyxwvut" in item else 1.0 for item in documents]

    def close(self):
        self.closed += 1


class BrokenReranker(AvoidingReranker):
    def score(self, query, documents):
        raise ValueError("boom")


@pytest.fixture
def config(tmp_path, monkeypatch):
    monkeypatch.setenv("SCIENTIA_EMBEDDING_BACKEND", "hash")
    config = AppConfig(data_dir=tmp_path)
    connection = connect(config)

    try:
        cursor = connection.execute(
            "INSERT INTO documents (title, file_path, file_hash, file_type) "
            "VALUES ('t', 'd.pdf', 'h', 'pdf')"
        )
        connection.commit()
        document = int(cursor.lastrowid)
    finally:
        connection.close()

    text = ("mot " * 200) + " zyxwvut " + ("mot " * 200)
    index_document_text(
        document,
        text,
        config=config,
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    return config


def test_reranker_order_drives_the_generation_context(config):
    generation = FakeGeneration()
    reranker = AvoidingReranker()

    answer = answer_question(
        "zyxwvut",
        config=config,
        permissions=PERMISSIONS,
        generation=generation,
        reranker=reranker,
    )

    first_passage = generation.users[0].split("Passage 2 :")[0]

    assert "zyxwvut" not in first_passage
    assert reranker.closed == 1
    assert answer.text.startswith("Réponse générée localement (fake)")


def test_a_failing_reranker_falls_back_to_the_hybrid_order(config):
    generation = FakeGeneration()
    reranker = BrokenReranker()

    answer = answer_question(
        "zyxwvut",
        config=config,
        permissions=PERMISSIONS,
        generation=generation,
        reranker=reranker,
    )

    assert "zyxwvut" in generation.users[0]
    assert reranker.closed == 1
    assert answer.text.startswith("Réponse générée localement (fake)")


def test_the_reranker_stays_loaded_when_the_session_keeps_it(config):
    reranker = AvoidingReranker()

    answer_question(
        "zyxwvut",
        config=config,
        permissions=PERMISSIONS,
        generation=FakeGeneration(),
        reranker=reranker,
        release_reranker=False,
    )

    assert reranker.closed == 0
