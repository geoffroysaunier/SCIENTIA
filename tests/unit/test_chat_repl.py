from types import SimpleNamespace

from scientia.chat import repl
from scientia.chat.answers import Answer
from scientia.chat.repl import format_citation, run_repl


class FakeReranker:
    def __init__(self):
        self.closed = 0

    def close(self):
        self.closed += 1


def _install_fake_answers(monkeypatch):
    calls = []
    citation = SimpleNamespace(document_id=1, chunk_id=2, score=0.5)

    def fake(conversation_id, question, **kwargs):
        calls.append((conversation_id, question, kwargs))

        return SimpleNamespace(
            answer=Answer(question=question, text=f"réponse {question}", citations=[citation])
        )

    monkeypatch.setattr(repl, "answer_in_conversation", fake)

    return calls


def test_repl_answers_until_an_empty_line_and_closes_the_reranker(monkeypatch):
    calls = _install_fake_answers(monkeypatch)
    inputs = iter(["Q1", "Q2", ""])
    output = []
    reranker = FakeReranker()

    asked = run_repl(
        7,
        config=None,
        permissions=None,
        generation=None,
        reranker=reranker,
        read=lambda prompt: next(inputs),
        write=output.append,
    )

    assert asked == 2
    assert [call[1] for call in calls] == ["Q1", "Q2"]
    assert all(call[0] == 7 for call in calls)
    assert all(call[2]["release_reranker"] is False for call in calls)
    assert reranker.closed == 1
    assert output[0] == "réponse Q1"
    assert output[1] == "Source : document 1, fragment 2, score 0.5000"


def test_repl_stops_at_end_of_input(monkeypatch):
    _install_fake_answers(monkeypatch)

    def read(prompt):
        raise EOFError

    asked = run_repl(
        1, config=None, permissions=None, generation=None, reranker=None, read=read
    )

    assert asked == 0


def test_context_citations_have_no_score():
    citation = SimpleNamespace(document_id=3, chunk_id=4, score=None)

    assert format_citation(citation) == "Source : document 3, fragment 4, contexte"
