"""RRF-only requests should not be compared with reranker confidence."""

from unittest.mock import Mock

from src.generation.pipeline import RegulatoryRAGPipeline
from src.schemas import QueryRequest
from tests.test_rrf import create_result


def test_reranking_disabled_returns_unscored_passages_without_generation():
    result = create_result("doc-A", 1, 0.9, "dense")
    index = Mock()
    index.search_dense.return_value = [result]
    index.search_sparse.return_value = [result]
    reranker = Mock()
    generator = Mock()
    pipeline = RegulatoryRAGPipeline(indexer=index, reranker=reranker, generator=generator)

    response = pipeline.query(QueryRequest(query="What does the document say?", enable_reranking=False))
    assert response.answer.startswith("RETRIEVAL_ONLY")
    assert not response.grounded
    assert response.confidence_score == 0.0
    assert len(response.retrieved_chunks) == 1
    reranker.rerank.assert_not_called()
    generator.generate.assert_not_called()
