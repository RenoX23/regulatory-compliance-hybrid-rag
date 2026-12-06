"""RRF-only requests can generate answers without claiming confidence."""

from unittest.mock import Mock

from src.generation.pipeline import RegulatoryRAGPipeline
from src.schemas import QueryRequest
from tests.test_rrf import create_result


def test_reranking_disabled_generates_from_retrieved_passages():
    result = create_result("doc-A", 1, 0.9, "dense")
    index = Mock()
    index.search_dense.return_value = [result]
    index.search_sparse.return_value = [result]
    reranker = Mock()
    generator = Mock()
    generator.generate.return_value = "A source-based response"
    pipeline = RegulatoryRAGPipeline(indexer=index, reranker=reranker, generator=generator)

    response = pipeline.query(QueryRequest(query="What does the document say?", enable_reranking=False))
    assert response.answer == "A source-based response"
    assert not response.grounded
    assert response.confidence_score == 0.0
    assert len(response.retrieved_chunks) == 1
    reranker.rerank.assert_not_called()
    generator.generate.assert_called_once()


def test_reranking_disabled_does_not_generate_when_no_passages_found():
    index = Mock()
    index.search_dense.return_value = []
    index.search_sparse.return_value = []
    generator = Mock()
    pipeline = RegulatoryRAGPipeline(indexer=index, reranker=Mock(), generator=generator)
    response = pipeline.query(QueryRequest(query="What does the document say?", enable_reranking=False))
    assert response.answer.startswith("INSUFFICIENT_REGULATORY_EVIDENCE")
    generator.generate.assert_not_called()


def test_provider_override_is_request_local(monkeypatch):
    result = create_result("doc-A", 1, 0.9, "dense")
    index = Mock()
    index.search_dense.return_value = [result]
    index.search_sparse.return_value = [result]
    default_generator, chosen_generator = Mock(), Mock()
    chosen_generator.generate.return_value = "Selected provider response"
    factory = Mock(return_value=chosen_generator)
    monkeypatch.setattr("src.generation.pipeline.get_llm_generator", factory)
    pipeline = RegulatoryRAGPipeline(indexer=index, reranker=Mock(), generator=default_generator)
    response = pipeline.query(QueryRequest(query="What does the document say?", enable_reranking=False, provider="groq"))
    assert response.answer == "Selected provider response"
    factory.assert_called_once_with("groq")
    default_generator.generate.assert_not_called()
