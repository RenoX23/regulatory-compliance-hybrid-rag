"""Check isolated source search without model downloads."""

from unittest.mock import Mock

import pytest

from src.indexing import official_index
from src.indexing.embeddings import BaseEmbeddings
from src.indexing.official_index import OfficialSnapshotIndex, expand_regulatory_query


class TestEmbeddings(BaseEmbeddings):
    """Small deterministic embedding fixture."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return [float("guarantee" in text.lower()), 1.0]

    @property
    def dimension(self) -> int:
        return 2


def test_search_preserves_source_metadata_and_isolates_indexes() -> None:
    chunks = [
        {"chunk_id": "a", "text": "default guarantee portfolio", "page_number": 17,
         "source_url": "https://example.org/source.pdf", "version_status": "version-review-required"},
        {"chunk_id": "b", "text": "borrower complaint process", "page_number": 8},
        {"chunk_id": "c", "text": "customer privacy data", "page_number": 9},
    ]
    first = OfficialSnapshotIndex(chunks, TestEmbeddings())
    second = OfficialSnapshotIndex([chunks[1]], TestEmbeddings())
    hit = first.search("default guarantee", top_k=1)[0]
    assert hit["chunk_id"] == "a"
    assert hit["page_number"] == 17
    assert hit["source_url"] == "https://example.org/source.pdf"
    assert hit["version_status"] == "version-review-required"
    assert second.search("default guarantee")[0]["chunk_id"] == "b"
    first.close()
    second.close()


def test_search_rejects_empty_query_and_duplicate_ids() -> None:
    chunk = {"chunk_id": "a", "text": "regulatory document"}
    with pytest.raises(ValueError, match="unique"):
        OfficialSnapshotIndex([chunk, chunk], TestEmbeddings())
    index = OfficialSnapshotIndex([chunk], TestEmbeddings())
    with pytest.raises(ValueError, match="empty"):
        index.search("  ")
    index.close()


def test_abbreviation_expansion_requires_complete_phrase() -> None:
    assert expand_regulatory_query("Default Loss Guarantee cap").endswith(" DLG")
    assert expand_regulatory_query("loss of guarantee").endswith("guarantee")


def test_failed_collection_population_is_cleaned_up(monkeypatch) -> None:
    collection = Mock(name="broken-collection")
    collection.name = "broken"
    collection.add.side_effect = RuntimeError("index failed")
    client = Mock()
    client.create_collection.return_value = collection
    monkeypatch.setattr(official_index.chromadb, "EphemeralClient", lambda: client)
    with pytest.raises(RuntimeError, match="index failed"):
        OfficialSnapshotIndex([{"chunk_id": "a", "text": "regulatory document"}], TestEmbeddings())
    client.delete_collection.assert_called_once_with(name="broken")
