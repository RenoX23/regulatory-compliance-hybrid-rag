"""Check optional reranking preserves source metadata."""

from unittest.mock import Mock

import pytest

from src.retrieval.official_reranker import rerank_passages


def test_reranking_orders_passages_and_preserves_provenance():
    model = Mock()
    model.predict.return_value = [0.1, 0.9]
    passages = [{"text": "first", "page_number": 1}, {"text": "second", "page_number": 2}]
    result = rerank_passages("question", passages, model, 1)
    assert result == [passages[1]]
    assert result[0]["page_number"] == 2


def test_reranking_rejects_wrong_score_count():
    model = Mock()
    model.predict.return_value = []
    with pytest.raises(ValueError, match="one score per passage"):
        rerank_passages("question", [{"text": "first"}], model, 1)


def test_reranking_rejects_non_finite_scores():
    model = Mock()
    model.predict.return_value = [float("nan")]
    with pytest.raises(ValueError, match="non-finite"):
        rerank_passages("question", [{"text": "first"}], model, 1)
