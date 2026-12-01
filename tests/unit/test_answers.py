import pytest

from scientia.chat.answers import answer_question
from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions
from scientia.ingest.indexing import index_document_text
from scientia.library.documents import import_document


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


@pytest.fixture
def indexed_document(config, tmp_path):
    file = tmp_path / "cours.pdf"
    file.write_bytes(b"contenu du cours")

    document = import_document(
        file,
        config=config,
        permissions=create_permissions("library:import"),
    )

    index_document_text(
        document.id,
        "La photosynthese permet aux plantes de produire des sucres.",
        config=config,
        permissions=create_permissions("ingest:index", "ingest:embed"),
    )

    return document


def test_answer_question_returns_cited_answer(config, indexed_document):
    answer = answer_question(
        "photosynthese des plantes",
        config=config,
        permissions=create_permissions(
            "chat:answer",
            "ingest:search",
            "ingest:embed",
        ),
    )

    assert answer.citations != []
    assert answer.citations[0].document_id == indexed_document.id
    assert "passage indexé" in answer.text


def test_answer_question_refuses_without_indexed_passage(config):
    answer = answer_question(
        "question sans document indexé",
        config=config,
        permissions=create_permissions(
            "chat:answer",
            "ingest:search",
            "ingest:embed",
        ),
    )

    assert answer.citations == []
    assert answer.text == (
        "Information non vérifiable : aucun passage indexé "
        "ne permet de répondre à cette question."
    )


def test_answer_question_rejects_empty_question(config):
    with pytest.raises(ValueError):
        answer_question(
            "   ",
            config=config,
            permissions=create_permissions(
                "chat:answer",
                "ingest:search",
                "ingest:embed",
            ),
        )


def test_answer_question_requires_permission(config, indexed_document):
    with pytest.raises(PermissionDenied):
        answer_question(
            "photosynthese des plantes",
            config=config,
        )
