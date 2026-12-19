from types import SimpleNamespace

from scientia.chat import answers
from scientia.chat.answers import Answer, answer_in_conversation
from scientia.core.permissions import create_permissions


def test_conversation_passes_generation_and_reranker_through(monkeypatch):
    received = {}

    def fake_answer(question, **kwargs):
        received.update(kwargs)
        return Answer(question=question, text="ok", citations=[])

    monkeypatch.setattr(answers, "answer_question", fake_answer)
    monkeypatch.setattr(
        answers, "add_chat_message", lambda *args, **kwargs: SimpleNamespace(id=1)
    )
    generation = object()
    reranker = object()

    result = answer_in_conversation(
        1,
        "q",
        permissions=create_permissions("chat:answer", "chat:write"),
        generation=generation,
        reranker=reranker,
        release_reranker=False,
    )

    assert result.answer.text == "ok"
    assert received["generation"] is generation
    assert received["reranker"] is reranker
    assert received["release_reranker"] is False
