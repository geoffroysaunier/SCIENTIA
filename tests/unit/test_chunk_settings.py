import pytest

from scientia.ingest.embeddings import FastEmbedBackend, HashBackend
from scientia.ingest.indexing import MAX_CHUNK_CHARS, chunk_settings


def test_minilm_profile_keeps_the_historical_values():
    assert chunk_settings(128) == (350, 70)


def test_long_context_models_are_capped():
    size, overlap = chunk_settings(8192)

    assert size == MAX_CHUNK_CHARS
    assert overlap == MAX_CHUNK_CHARS // 5


def test_tiny_models_keep_a_usable_chunk_size():
    assert chunk_settings(8) == (50, 10)


@pytest.mark.parametrize("value", [0, -1])
def test_invalid_token_limit_is_rejected(value):
    with pytest.raises(ValueError):
        chunk_settings(value)


def test_overlap_is_always_smaller_than_size():
    for tokens in (1, 16, 64, 128, 256, 512, 4096):
        size, overlap = chunk_settings(tokens)

        assert 0 <= overlap < size


def test_backends_declare_their_token_limit(tmp_path):
    assert HashBackend().max_tokens == 128
    assert FastEmbedBackend(tmp_path).max_tokens == 128
