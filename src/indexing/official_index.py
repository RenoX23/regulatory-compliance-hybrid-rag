"""Isolated, in-memory hybrid search over verified source snapshots.

This prototype never opens or writes the legacy persistent indexes.
"""

import hashlib
import json
import logging
import os
import re
import tempfile
from pathlib import Path
from typing import Any
from uuid import uuid4

import chromadb
import numpy as np
from rank_bm25 import BM25Okapi

from src.indexing.embeddings import BaseEmbeddings
from src.indexing.sparse_index import RegulatoryTokenizer

logger = logging.getLogger(__name__)


def cached_embeddings(texts: list[str], embeddings: BaseEmbeddings, cache_dir: Path, model_key: str) -> np.ndarray:
    """Reuse vectors only when the ordered texts and embedding model match."""
    payload = json.dumps({"model": model_key, "texts": texts}, ensure_ascii=False, separators=(",", ":"))
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    path = cache_dir / f"{digest}.npy"
    try:
        vectors = np.load(path, allow_pickle=False)
        if not isinstance(vectors, np.ndarray):
            vectors.close()
            raise ValueError("Embedding cache is not an array")
        if vectors.shape == (len(texts), embeddings.dimension) and np.isfinite(vectors).all():
            return np.asarray(vectors, dtype=np.float32)
        logger.warning("Ignoring invalid official embedding cache %s", path.name)
    except FileNotFoundError:
        pass
    except (OSError, ValueError, EOFError, TypeError):
        logger.warning("Ignoring unreadable official embedding cache %s", path.name)

    vectors = np.asarray(embeddings.embed_documents(texts), dtype=np.float32)
    if vectors.shape != (len(texts), embeddings.dimension) or not np.isfinite(vectors).all():
        raise ValueError("Embedding output has an invalid shape or contains non-finite values")
    cache_dir.mkdir(parents=True, exist_ok=True)
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=cache_dir, suffix=".npy", delete=False) as output:
            temporary_path = Path(output.name)
            np.save(output, vectors, allow_pickle=False)
        os.replace(temporary_path, path)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)
    return vectors


def expand_regulatory_query(query: str) -> str:
    """Add the RBI abbreviation when a query spells out default loss guarantee."""
    if re.search(r"\bdefault\s+loss\s+guarantee\b", query, re.IGNORECASE):
        return query + " DLG"
    return query


class OfficialSnapshotIndex:
    """Build independent dense and sparse indexes for source-backed chunks."""

    def __init__(self, chunks: list[dict[str, Any]], embeddings: BaseEmbeddings,
                 cache_dir: Path | None = None, model_key: str | None = None):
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
        if cache_dir is not None and not model_key:
            raise ValueError("A model key is required for cached embeddings")
        if cache_dir is not None and model_key:
            # Sharing per-document vectors makes both the combined and individual indexes fast.
            groups: dict[str, list[int]] = {}
            for index, chunk in enumerate(chunks):
                groups.setdefault(str(chunk.get("source_id", "")), []).append(index)
            vectors = np.empty((len(texts), embeddings.dimension), dtype=np.float32)
            for positions in groups.values():
                group_texts = [texts[index] for index in positions]
                vectors[positions] = cached_embeddings(group_texts, embeddings, cache_dir, model_key)
        else:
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
