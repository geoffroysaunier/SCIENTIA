import pytest

from scientia.chat.answers import REFUSAL_TEXT, answer_question
from scientia.core.config import AppConfig
from scientia.core.database import connect
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.indexing import index_document_text

TEXT = "Alpha beta gamma delta. " * 40
SEARCH = ("chat:answer", "ingest:search", "ingest:embed")


class FakeGeneration:
    name = "fake"

    def __init__(self, reply="Réponse du modèle.", error=None):
        self.reply = reply
        self.error = error
        self.calls = []

    def generate(self, system, user, max_tokens=400):
        self.calls.append((system, user, max_tokens))

        if self.error is not None:
            raise self.error

        return self.reply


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
        document_id = int(cursor.lastrowid)
    finally:
        connection.close()

    index_document_text(
        document_id,
        TEXT,
        config=config,
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    return config


def _ask(config, generation, *extra):
    return answer_question(
        "Alpha beta gamma delta",
        config=config,
        permissions=create_permissions(*SEARCH, *extra),
        generation=generation,
    )


def test_generated_answer_is_grounded_on_the_passage(config):
    generation = FakeGeneration()

    answer = _ask(config, generation, "chat:generate")

    assert answer.text.startswith("Réponse générée localement (fake)")
    assert "Réponse du modèle." in answer.text
    assert answer.citations
    system, user, _ = generation.calls[0]
    assert "uniquement" in system
    assert user.startswith("Passage 1 :")
    assert "Alpha beta gamma" in user
    assert "Question : Alpha beta gamma delta" in user


def test_refusal_returns_the_standard_message_without_citations(config):
    answer = _ask(config, FakeGeneration("Information non vérifiable."), "chat:generate")

    assert answer.text == REFUSAL_TEXT
    assert answer.citations == []


@pytest.mark.parametrize("generation", [FakeGeneration(""), FakeGeneration(error=RuntimeError("x"))])
def test_failure_or_empty_output_falls_back_to_the_excerpt(config, generation):
    answer = _ask(config, generation, "chat:generate")

    assert answer.text.startswith("Réponse provisoire")
    assert answer.citations


def test_generation_requires_its_permission(config):
    with pytest.raises(PermissionDenied):
        _ask(config, FakeGeneration())


def test_without_generation_the_excerpt_is_kept(config):
    assert _ask(config, None).text.startswith("Réponse provisoire")
