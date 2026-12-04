"""Verify that reproducibility settings reach the embedding model loader."""

import sys
from types import SimpleNamespace
from unittest.mock import Mock

from src.indexing.embeddings import SentenceTransformerEmbeddings


def test_sentence_transformer_receives_revision(monkeypatch):
    model = Mock()
    model.get_embedding_dimension.return_value = 384
    factory = Mock(return_value=model)
    monkeypatch.setitem(sys.modules, "sentence_transformers", SimpleNamespace(SentenceTransformer=factory))
    embedding = SentenceTransformerEmbeddings(model_name="example", device="cpu", revision="abc123")
    factory.assert_called_once_with("example", device="cpu", revision="abc123")
    assert embedding.dimension == 384
