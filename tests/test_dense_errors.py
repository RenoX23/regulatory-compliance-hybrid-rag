"""Check dense-index failures are explicit when requested data is absent."""

from unittest.mock import Mock

import pytest

from src.indexing.dense_index import ChromaDenseIndex


def test_dense_query_rejects_missing_requested_fields() -> None:
    index = ChromaDenseIndex.__new__(ChromaDenseIndex)
    index.collection = Mock()
    index.collection.count.return_value = 1
    index.collection.query.return_value = {"ids": [["a"]], "documents": None, "metadatas": None, "distances": None}
    index.embedding_provider = Mock()
    index.embedding_provider.embed_query.return_value = [0.1, 0.2]

    with pytest.raises(RuntimeError, match="omitted requested"):
        index.query("example")
