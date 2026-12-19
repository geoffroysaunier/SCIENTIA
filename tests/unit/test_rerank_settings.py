import os
from types import SimpleNamespace

import pytest

from scientia.search.rerank import (
    RERANK_BATCH_SIZE,
    FastEmbedReranker,
    RerankSettings,
    rerank_settings,
)


def test_defaults_use_all_logical_cpus_and_a_small_batch():
    settings = rerank_settings({})

    assert settings.threads == os.cpu_count()
    assert settings.batch_size == RERANK_BATCH_SIZE


def test_environment_overrides_threads_and_batch():
    settings = rerank_settings(
        {"SCIENTIA_RERANK_THREADS": "4", "SCIENTIA_RERANK_BATCH": "8"}
    )

    assert settings == RerankSettings(threads=4, batch_size=8)


@pytest.mark.parametrize("value", ["0", "-2", "abc"])
def test_invalid_values_are_rejected(value):
    with pytest.raises(ValueError, match="SCIENTIA_RERANK_THREADS"):
        rerank_settings({"SCIENTIA_RERANK_THREADS": value})


def test_settings_reach_the_encoder(tmp_path):
    seen = {}

    class FakeEncoder:
        def __init__(self, **kwargs):
            seen["init"] = kwargs

        def rerank(self, query, documents, batch_size=64):
            seen["batch_size"] = batch_size

            return [1.0 for _ in documents]

    reranker = FastEmbedReranker(
        tmp_path,
        SimpleNamespace(TextCrossEncoder=FakeEncoder),
        RerankSettings(threads=4, batch_size=2),
    )

    assert reranker.score("question", ["a", "b"]) == [1.0, 1.0]
    assert seen["init"]["threads"] == 4
    assert seen["batch_size"] == 2
