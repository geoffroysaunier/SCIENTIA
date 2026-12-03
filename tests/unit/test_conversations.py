import pytest

from scientia.chat.conversations import (
    add_chat_message,
    create_conversation,
    list_chat_messages,
)
from scientia.core.config import AppConfig
from scientia.core.permissions import PermissionDenied, create_permissions


@pytest.fixture
def config(tmp_path):
    return AppConfig(data_dir=tmp_path)


def test_create_conversation_stores_title(config):
    conversation = create_conversation(
        "Question sur la photosynthese",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    assert conversation.id == 1
    assert conversation.title == "Question sur la photosynthese"


def test_add_chat_message_stores_user_and_assistant_messages(config):
    conversation = create_conversation(
        "Question sur la photosynthese",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    user_message = add_chat_message(
        conversation.id,
        "utilisateur",
        "Explique la photosynthese.",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    assistant_message = add_chat_message(
        conversation.id,
        "assistant",
        "La photosynthese permet aux plantes de produire des sucres.",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    messages = list_chat_messages(conversation.id, config=config)

    assert [message.id for message in messages] == [
        user_message.id,
        assistant_message.id,
    ]
    assert [message.role for message in messages] == [
        "utilisateur",
        "assistant",
    ]


def test_add_chat_message_rejects_invalid_role(config):
    conversation = create_conversation(
        "Question sur la photosynthese",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    with pytest.raises(ValueError):
        add_chat_message(
            conversation.id,
            "systeme",
            "Message invalide",
            config=config,
            permissions=create_permissions("chat:write"),
        )


def test_add_chat_message_requires_existing_conversation(config):
    with pytest.raises(ValueError):
        add_chat_message(
            999,
            "utilisateur",
            "Message",
            config=config,
            permissions=create_permissions("chat:write"),
        )


def test_create_conversation_requires_permission(config):
    with pytest.raises(PermissionDenied):
        create_conversation("Question", config=config)

from scientia.chat.conversations import list_conversations


def test_list_conversations_returns_created_conversations(config):
    first = create_conversation(
        "Premiere conversation",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    second = create_conversation(
        "Seconde conversation",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    conversations = list_conversations(
        config=config,
        permissions=create_permissions("chat:read"),
    )

    assert [conversation.id for conversation in conversations] == [
        second.id,
        first.id,
    ]
    assert [conversation.title for conversation in conversations] == [
        "Seconde conversation",
        "Premiere conversation",
    ]


def test_list_conversations_requires_permission(config):
    with pytest.raises(PermissionDenied):
        list_conversations(config=config)

from scientia.chat.conversations import delete_conversation


def test_delete_conversation_removes_conversation_and_messages(config):
    conversation = create_conversation(
        "Conversation a supprimer",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    add_chat_message(
        conversation.id,
        "utilisateur",
        "Question",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    delete_conversation(
        conversation.id,
        config=config,
        permissions=create_permissions("chat:delete"),
    )

    assert list_chat_messages(conversation.id, config=config) == []
    assert conversation.id not in [
        item.id
        for item in list_conversations(
            config=config,
            permissions=create_permissions("chat:read"),
        )
    ]


def test_delete_conversation_rejects_unknown_conversation(config):
    with pytest.raises(ValueError):
        delete_conversation(
            999,
            config=config,
            permissions=create_permissions("chat:delete"),
        )


def test_delete_conversation_requires_permission(config):
    conversation = create_conversation(
        "Conversation protegee",
        config=config,
        permissions=create_permissions("chat:write"),
    )

    with pytest.raises(PermissionDenied):
        delete_conversation(conversation.id, config=config)
