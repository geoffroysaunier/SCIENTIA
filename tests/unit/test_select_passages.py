import pytest

from scientia.chat import context
from scientia.chat.context import Passage, is_reference_chunk, select_passages
from scientia.search.semantic import ChunkSearchResult


def _result(index):
    return ChunkSearchResult(
        chunk_id=index, document_id=1, chunk_index=index, text=f"t{index}", score=0.5
    )


@pytest.fixture
def lengths(monkeypatch):
    sizes = {}

    def fake_build(result, config=None, window=1):
        size = sizes.get(result.chunk_index, 10)
        ids = [result.chunk_index - 1, result.chunk_index, result.chunk_index + 1]
        return Passage(text="x" * size, chunk_ids=ids)

    monkeypatch.setattr(context, "build_passage", fake_build)
    return sizes


def test_overlapping_passages_are_skipped(lengths):
    results = [_result(10), _result(11), _result(50), _result(60)]

    selected = select_passages(results, max_passages=3)

    assert [result.chunk_index for result, _ in selected] == [10, 50, 60]


def test_max_passages_is_respected(lengths):
    results = [_result(10), _result(50), _result(90)]

    assert len(select_passages(results, max_passages=1)) == 1


def test_character_budget_skips_passages_that_do_not_fit(lengths):
    lengths.update({10: 2000, 50: 2000, 90: 500})
    results = [_result(10), _result(50), _result(90)]

    selected = select_passages(results, max_passages=3, max_chars=3000)

    assert [result.chunk_index for result, _ in selected] == [10, 90]


def test_the_first_passage_is_kept_even_if_it_exceeds_the_budget(lengths):
    lengths[10] = 5000

    selected = select_passages([_result(10)], max_passages=3, max_chars=1000)

    assert len(selected) == 1


def test_reference_chunks_are_skipped(lengths):
    reference = ChunkSearchResult(
        chunk_id=10,
        document_id=1,
        chunk_index=10,
        text="differences. Phys. Rev. Lett., 78:2690, 1997. [27] C. Jarzynski.",
        score=0.9,
    )

    selected = select_passages([reference, _result(50)], max_passages=3)

    assert [result.chunk_index for result, _ in selected] == [50]


def test_is_reference_chunk_needs_two_markers():
    assert is_reference_chunk("Phys. Rev. E, 89:012127, 2014.")
    assert not is_reference_chunk("Voir Phys. Rev. pour la preuve de ⟨exp(−βW)⟩.")
    assert not is_reference_chunk("Le rapport 3:1 est conservé.")
