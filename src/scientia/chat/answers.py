from dataclasses import dataclass

from scientia.core.permissions import Permissions, check_permission
from scientia.ingest.search import search_chunks


@dataclass(frozen=True)
class AnswerCitation:
    document_id: int
    chunk_id: int
    score: float


@dataclass(frozen=True)
class Answer:
    question: str
    text: str
    citations: list[AnswerCitation]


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

    citations = [
        AnswerCitation(
            document_id=result.document_id,
            chunk_id=result.chunk_id,
            score=result.score,
        )
        for result in results
    ]

    return Answer(
        question=question,
        text=(
            f"Réponse provisoire fondée sur un passage indexé : "
            f"{best.text}"
        ),
        citations=citations,
    )
