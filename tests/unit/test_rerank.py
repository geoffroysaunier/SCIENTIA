import pytest

from scientia.core.config import AppConfig
from scientia.search.rerank import (
    RERANK_ENV,
    FastEmbedReranker,
    RerankSettings,
    get_reranker,
    rerank_cache_dir,
    rerank_results,
)
from scientia.search.semantic import ChunkSearchResult


class FakeReranker:
    name = "fake"

    def score(self, query, documents):
        return [float(document.count("x")) for document in documents]

    def close(self):
        pass


class FakeEncoder:
    def __init__(self, model_name, cache_dir, local_files_only=False, threads=None):
        self.local_files_only = local_files_only
        self.threads = threads
        self.batch_size = None

    def rerank(self, query, documents, batch_size=64):
        self.batch_size = batch_size

        return iter([0.1] * (len(documents) - 1) + [0.9])


class FakeModule:
    TextCrossEncoder = FakeEncoder


def _result(index, text):
    return ChunkSearchResult(
        chunk_id=index, document_id=1, chunk_index=index, text=text, score=0.5
    )


def test_rerank_results_orders_by_score_and_keeps_scores():
    results = [_result(1, "x"), _result(2, "xxx"), _result(3, "xx")]

    ranked = rerank_results("q", results, FakeReranker())

    assert [item.chunk_id for item, _ in ranked] == [2, 3, 1]
    assert [score for _, score in ranked] == [3.0, 2.0, 1.0]


def test_rerank_results_truncates_to_the_candidate_limit():
    results = [_result(1, "x"), _result(2, "x"), _result(3, "xxxx")]

    ranked = rerank_results("q", results, FakeReranker(), limit=2)

    assert {item.chunk_id for item, _ in ranked} == {1, 2}


def test_rerank_results_handles_no_candidates():
    assert rerank_results("q", [], FakeReranker()) == []


def test_get_reranker_requires_a_downloaded_model(tmp_path):
    assert get_reranker(AppConfig(data_dir=tmp_path)) is None


def test_get_reranker_returns_a_backend_once_the_cache_is_filled(tmp_path):
    config = AppConfig(data_dir=tmp_path)
    cache = rerank_cache_dir(config)
    cache.mkdir(parents=True)
    (cache / "marker").write_text("x", encoding="utf-8")

    assert isinstance(get_reranker(config), FastEmbedReranker)


def test_get_reranker_can_be_disabled(tmp_path, monkeypatch):
    config = AppConfig(data_dir=tmp_path)
    cache = rerank_cache_dir(config)
    cache.mkdir(parents=True)
    (cache / "marker").write_text("x", encoding="utf-8")
    monkeypatch.setenv(RERANK_ENV, "none")

    assert get_reranker(config) is None


def test_fastembed_reranker_loads_lazily_offline_and_can_be_closed(tmp_path):
    reranker = FastEmbedReranker(
        tmp_path, FakeModule, RerankSettings(threads=6, batch_size=3)
    )

    assert reranker.score("q", []) == []
    assert reranker.score("q", ["a", "b"]) == pytest.approx([0.1, 0.9])
    assert reranker._encoder.local_files_only is True
    assert reranker._encoder.threads == 6
    assert reranker._encoder.batch_size == 3

    reranker.close()

    assert reranker._encoder is None
