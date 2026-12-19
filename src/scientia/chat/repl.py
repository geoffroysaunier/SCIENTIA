from collections.abc import Callable
from typing import Any

from scientia.chat.answers import answer_in_conversation

QUIT_COMMANDS = frozenset({"", "/quit", "/exit"})


def format_citation(citation: Any) -> str:
    if citation.score is None:
        detail = "contexte"
    else:
        detail = f"score {citation.score:.4f}"

    return (
        f"Source : document {citation.document_id}, "
        f"fragment {citation.chunk_id}, {detail}"
    )


def run_repl(
    conversation_id: int,
    *,
    config: Any,
    permissions: Any,
    generation: Any,
    reranker: Any,
    limit: int = 3,
    read: Callable[[str], str] = input,
    write: Callable[[str], None] = print,
) -> int:
    asked = 0

    try:
        while True:
            try:
                question = read("> ").strip()
            except EOFError:
                break

            if question in QUIT_COMMANDS:
                break

            result = answer_in_conversation(
                conversation_id,
                question,
                config=config,
                permissions=permissions,
                limit=limit,
                generation=generation,
                reranker=reranker,
                release_reranker=False,
            )
            write(result.answer.text)

            for citation in result.answer.citations:
                write(format_citation(citation))

            asked += 1
    finally:
        if reranker is not None:
            reranker.close()

    return asked
