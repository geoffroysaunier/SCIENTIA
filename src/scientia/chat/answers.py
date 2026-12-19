import sys
from dataclasses import dataclass

from scientia.chat.context import (
    DEFAULT_WINDOW,
    GENERATION_CANDIDATES,
    GENERATION_PASSAGES,
    GENERATION_WINDOW,
    select_passages,
)
from scientia.chat.conversations import add_chat_message
from scientia.chat.excerpt import format_excerpt
from scientia.chat.generation import GenerationBackend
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

SYSTEM_PROMPT = (
    "Tu es un assistant scientifique. Réponds en français, en trois phrases au maximum, "
    "uniquement à partir des passages fournis. N'ajoute aucune information extérieure. "
    "Donne d'abord la définition générale lorsqu'elle figure dans les passages. "
    "Si les passages ne permettent pas de répondre à la question, réponds exactement : "
    "Information non vérifiable."
)
REFUSAL_MARKER = "information non vérifiable"
REFUSAL_TEXT = (
    "Information non vérifiable : le passage retrouvé ne permet pas de répondre "
    "à cette question."
)
MAX_ANSWER_TOKENS = 300


def _generate_answer(
    question: str,
    passage_texts: list[str],
    generation: GenerationBackend,
    permissions: Permissions | None,
) -> str | None:
    check_permission(permissions or Permissions(), "chat:generate")

    blocks = "\n\n".join(
        f"Passage {number} :\n{text}" for number, text in enumerate(passage_texts, 1)
    )
    user = f"{blocks}\n\nQuestion : {question}"

    try:
        text = generation.generate(SYSTEM_PROMPT, user, MAX_ANSWER_TOKENS).strip()
    except (RuntimeError, ValueError, OSError) as error:
        print(f"Génération impossible, extrait brut affiché : {error}", file=sys.stderr)
        return None

    if not text:
        return None

    if REFUSAL_MARKER in text.lower():
        return REFUSAL_TEXT

    return text


def answer_question(
    question: str,
    config=None,
    permissions: Permissions | None = None,
    limit: int = 3,
    generation: GenerationBackend | None = None,
) -> Answer:
    check_permission(permissions or Permissions(), "chat:answer")

    if not question.strip():
        raise ValueError("La question ne peut pas être vide")

    results = search_chunks(
        question,
        config=config,
        permissions=permissions,
        limit=limit if generation is None else max(limit * 4, GENERATION_CANDIDATES),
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

    selected = select_passages(
        results,
        config=config,
        max_passages=1 if generation is None else max(limit, GENERATION_PASSAGES),
        window=DEFAULT_WINDOW if generation is None else GENERATION_WINDOW,
    )
    passage_texts = [passage.text for _, passage in selected]

    citations = [
        AnswerCitation(
            document_id=result.document_id,
            chunk_id=chunk_id,
            score=result.score if chunk_id == result.chunk_id else None,
        )
        for result, passage in selected
        for chunk_id in passage.chunk_ids
    ]

    if generation is not None:
        generated = _generate_answer(question, passage_texts, generation, permissions)

        if generated == REFUSAL_TEXT:
            return Answer(question=question, text=REFUSAL_TEXT, citations=[])

        if generated:
            return Answer(
                question=question,
                text=(
                    f"Réponse générée localement ({generation.name}) "
                    f"à partir de {len(selected)} passage(s) indexé(s) : {generated}"
                ),
                citations=citations,
            )

    return Answer(
        question=question,
        text=(
            f"Réponse provisoire fondée sur un passage indexé : "
            f"{format_excerpt(passage_texts[0])}"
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
