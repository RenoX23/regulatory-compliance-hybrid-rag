"""Check Gemini embedding response handling without network access."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.indexing.embeddings import GeminiEmbeddings
from src.config import settings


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


def test_gemini_embedding_client_configures_timeout(monkeypatch):
    from google import genai

    client = Mock()
    monkeypatch.setattr(genai, "Client", client)
    monkeypatch.setattr(settings, "OUTBOUND_TIMEOUT_SECONDS", 12.5)
    GeminiEmbeddings(api_key="test-key")
    assert client.call_args.kwargs["http_options"].timeout == 12500
