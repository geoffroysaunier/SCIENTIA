from dataclasses import dataclass

from scientia.chat.context import build_passage
from scientia.chat.conversations import add_chat_message
from scientia.chat.excerpt import format_excerpt
from scientia.core.permissions import Permissions, check_permission
from scientia.ingest.search import search_chunks


@dataclass(frozen=True)
class AnswerCitation:
    document_id: int
    chunk_id: int
    score: float | None = None


@dataclass(frozen=True)
class Answer:
    question: str
    text: str
    citations: list[AnswerCitation]

@dataclass(frozen=True)
class ConversationAnswer:
    answer: Answer
    user_message_id: int
    assistant_message_id: int

def answer_question(
    question: str,
    config=None,
    permissions: Permissions | None = None,
    limit: int = 3,
) -> Answer:
    check_permission(permissions or Permissions(), "chat:answer")

    if not question.strip():
        raise ValueError("La question ne peut pas être vide")

    results = search_chunks(
        question,
        config=config,
        permissions=permissions,
        limit=limit,
    )

    if not results:
        return Answer(
            question=question,
            text=(
                "Information non vérifiable : aucun passage indexé "
                "ne permet de répondre à cette question."
            ),
            citations=[],
        )

    best = results[0]

    passage = build_passage(best, config=config)

    citations = [
        AnswerCitation(
            document_id=best.document_id,
            chunk_id=chunk_id,
            score=best.score if chunk_id == best.chunk_id else None,
        )
        for chunk_id in passage.chunk_ids
    ]

    return Answer(
        question=question,
        text=(
            f"Réponse provisoire fondée sur un passage indexé : "
            f"{format_excerpt(passage.text)}"
        ),
        citations=citations,
    )

def answer_in_conversation(
    conversation_id: int,
    question: str,
    config=None,
    permissions: Permissions | None = None,
    limit: int = 3,
) -> ConversationAnswer:
    check_permission(permissions or Permissions(), "chat:answer")
    check_permission(permissions or Permissions(), "chat:write")

    answer = answer_question(
        question,
        config=config,
        permissions=permissions,
        limit=limit,
    )

    user_message = add_chat_message(
        conversation_id,
        "utilisateur",
        question,
        config=config,
        permissions=permissions,
    )

    assistant_message = add_chat_message(
        conversation_id,
        "assistant",
        answer.text,
        config=config,
        permissions=permissions,
    )

    return ConversationAnswer(
        answer=answer,
        user_message_id=user_message.id,
        assistant_message_id=assistant_message.id,
    )
