"""Isolated, in-memory hybrid search over verified source snapshots.

This prototype never opens or writes the legacy persistent indexes.
"""

import re
from typing import Any
from uuid import uuid4

import chromadb
import numpy as np
from rank_bm25 import BM25Okapi

from src.indexing.embeddings import BaseEmbeddings
from src.indexing.sparse_index import RegulatoryTokenizer


def expand_regulatory_query(query: str) -> str:
    """Add the RBI abbreviation when a query spells out default loss guarantee."""
    if re.search(r"\bdefault\s+loss\s+guarantee\b", query, re.IGNORECASE):
        return query + " DLG"
    return query


class OfficialSnapshotIndex:
    """Build independent dense and sparse indexes for source-backed chunks."""

    def __init__(self, chunks: list[dict[str, Any]], embeddings: BaseEmbeddings):
        if not chunks:
            raise ValueError("Cannot index an empty source corpus")
        ids = [chunk["chunk_id"] for chunk in chunks]
        if len(set(ids)) != len(ids):
            raise ValueError("Chunk IDs must be unique")
        self.chunks = {chunk["chunk_id"]: dict(chunk) for chunk in chunks}
        self.ids = ids
        self.embeddings = embeddings
        self.tokenizer = RegulatoryTokenizer()
        texts = [chunk["text"] for chunk in chunks]
        tokens = [self.tokenizer.tokenize(text) for text in texts]
        if not any(tokens):
            raise ValueError("Source corpus contains no searchable tokens")
        self.sparse = BM25Okapi(tokens)
        vectors = np.asarray(embeddings.embed_documents(texts), dtype=np.float32)
        self.client = chromadb.EphemeralClient()
        self.dense = self.client.create_collection(name=f"official_{uuid4().hex}", metadata={"hnsw:space": "cosine"})
        try:
            self.dense.add(ids=ids, documents=texts, embeddings=vectors)
        except Exception:
            self.client.delete_collection(name=self.dense.name)
            raise

    def search(self, query: str, top_k: int = 3, candidate_k: int = 20) -> list[dict[str, Any]]:
        """Fuse dense and positive-scoring BM25 ranks, preserving source metadata."""
        if not query.strip():
            raise ValueError("Query must not be empty")
        if top_k < 1 or candidate_k < 1:
            raise ValueError("top_k and candidate_k must be positive")
        candidate_k = min(candidate_k, len(self.ids))
        dense_ids = self.dense.query(
            query_embeddings=np.asarray([self.embeddings.embed_query(query)], dtype=np.float32), n_results=candidate_k
        )["ids"][0]
        scores = self.sparse.get_scores(self.tokenizer.tokenize(expand_regulatory_query(query)))
        sparse_order = sorted(range(len(scores)), key=lambda index: scores[index], reverse=True)
        sparse_ids = [self.ids[i] for i in sparse_order[:candidate_k] if scores[i] > 0]
        fused: dict[str, float] = {}
        for ranking in (dense_ids, sparse_ids):
            for rank, chunk_id in enumerate(ranking, start=1):
                fused[chunk_id] = fused.get(chunk_id, 0.0) + 1.0 / (60 + rank)
        ordered = sorted(fused, key=lambda chunk_id: (-fused[chunk_id], chunk_id))[:top_k]
        return [{**self.chunks[chunk_id], "rrf_score": fused[chunk_id]} for chunk_id in ordered]

    def close(self) -> None:
        """Release the temporary Chroma collection."""
        self.client.delete_collection(name=self.dense.name)
