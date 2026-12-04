"""Check Gemini embedding response handling without network access."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.indexing.embeddings import GeminiEmbeddings


def test_gemini_reads_embeddings_response_and_rejects_empty_result():
    provider = GeminiEmbeddings.__new__(GeminiEmbeddings)
    provider.model = "test-model"
    models = Mock()
    models.embed_content.return_value = SimpleNamespace(embeddings=[SimpleNamespace(values=[0.1, 0.2])])
    provider.client = SimpleNamespace(models=models)
    assert provider.embed_documents(["first", "second"]) == [[0.1, 0.2], [0.1, 0.2]]
    assert provider.embed_query("question") == [0.1, 0.2]
    models.embed_content.return_value = SimpleNamespace(embeddings=[])
    with pytest.raises(ValueError, match="empty embedding"):
        provider.embed_query("question")
