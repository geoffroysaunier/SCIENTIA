import pytest

from scientia.ingest.chunking import chunk_text


def test_chunk_text_returns_single_chunk_for_short_text():
    chunks = chunk_text("Texte court")

    assert len(chunks) == 1
    assert chunks[0].index == 0
    assert chunks[0].text == "Texte court"


def test_chunk_text_splits_long_text_with_overlap():
    text = "a" * 250
    chunks = chunk_text(
        text,
        chunk_size=100,
        overlap=20,
    )

    assert len(chunks) == 3
    assert chunks[0].text == "a" * 100
    assert chunks[1].text == "a" * 100
    assert chunks[2].text == "a" * 90


def test_chunk_text_returns_empty_list_for_empty_text():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_chunk_text_rejects_invalid_parameters():
    with pytest.raises(ValueError):
        chunk_text("Texte", chunk_size=0)

    with pytest.raises(ValueError):
        chunk_text("Texte", chunk_size=100, overlap=100)

    with pytest.raises(ValueError):
        chunk_text("Texte", chunk_size=100, overlap=-1)


def test_chunk_text_cuts_on_word_boundaries():
    words = [f"mot{number:03d}" for number in range(100)]
    chunks = chunk_text(" ".join(words), chunk_size=50, overlap=10)

    seen = set()
    for chunk in chunks:
        assert len(chunk.text) <= 50
        for word in chunk.text.split():
            assert word in words
            seen.add(word)

    assert seen == set(words)
