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

from scientia.chat.answers import answer_in_conversation
from scientia.chat.conversations import (
    create_conversation,
    list_chat_messages,
)


def test_answer_in_conversation_stores_question_and_answer(
    config,
    indexed_document,
):
    conversation = create_conversation(
        "Photosynthese",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    result = answer_in_conversation(
        conversation.id,
        "photosynthese des plantes",
        config=config,
        permissions=create_permissions(
            "chat:answer",
            "chat:write",
            "ingest:search",
            "ingest:embed",
        ),
    )

    messages = list_chat_messages(conversation.id, config=config)

    assert result.user_message_id == messages[0].id
    assert result.assistant_message_id == messages[1].id
    assert messages[0].role == "utilisateur"
    assert messages[0].content == "photosynthese des plantes"
    assert messages[1].role == "assistant"
    assert messages[1].content == result.answer.text
    assert result.answer.citations != []


def test_answer_in_conversation_stores_refusal(config):
    conversation = create_conversation(
        "Question sans source",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    result = answer_in_conversation(
        conversation.id,
        "question sans document indexé",
        config=config,
        permissions=create_permissions(
            "chat:answer",
            "chat:write",
            "ingest:search",
            "ingest:embed",
        ),
    )

    messages = list_chat_messages(conversation.id, config=config)

    assert result.answer.citations == []
    assert messages[1].content.startswith("Information non vérifiable")


def test_answer_in_conversation_requires_permissions(
    config,
    indexed_document,
):
    conversation = create_conversation(
        "Photosynthese",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    with pytest.raises(PermissionDenied):
        answer_in_conversation(
            conversation.id,
            "photosynthese des plantes",
            config=config,
            permissions=create_permissions("chat:write"),
        )
