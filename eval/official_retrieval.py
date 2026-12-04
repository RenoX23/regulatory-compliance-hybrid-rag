"""Small exploratory retrieval check against the original RBI PDF snapshot."""

import argparse
import json
from pathlib import Path

from src.indexing.embeddings import OFFICIAL_EMBEDDING_MODEL, OFFICIAL_EMBEDDING_REVISION, SentenceTransformerEmbeddings
from src.indexing.official_index import OfficialSnapshotIndex, expand_regulatory_query
from src.ingestion.official_snapshots import chunk_source_pages, extract_snapshot
from src.retrieval.official_reranker import RERANKER_MODEL, RERANKER_REVISION


def passage_hit(results: list[dict], case: dict) -> bool:
    """Return whether a result contains the labeled evidence on the labeled page."""
    return any(c["page_number"] == case["page"] and case["evidence"].lower() in c["text"].lower() for c in results)


def run(source_id: str = "rbi-digital-lending-2025", cases_file: str = "official_retrieval_cases.json", rerank: bool = False, expand_rerank: bool = False, chunk_size: int = 250, overlap: int = 30) -> dict:
    """Compare dense and hybrid hit rate on the reviewed passage examples."""
    root = Path(__file__).resolve().parent.parent
    cases = json.loads((root / "eval" / cases_file).read_text(encoding="utf-8"))
    chunks = chunk_source_pages(extract_snapshot(root / "corpus", source_id), chunk_size=chunk_size, overlap=overlap)
    embedding = SentenceTransformerEmbeddings(model_name=OFFICIAL_EMBEDDING_MODEL, device="cpu", revision=OFFICIAL_EMBEDDING_REVISION)
    index = OfficialSnapshotIndex(chunks, embedding)
    model = None
    records = []
    try:
        if rerank:
            from sentence_transformers import CrossEncoder
            model = CrossEncoder(RERANKER_MODEL, device="cpu", revision=RERANKER_REVISION)
        for case in cases:
            dense_ids = index.dense.query(query_embeddings=[embedding.embed_query(case["query"])], n_results=3)["ids"][0]
            dense = [index.chunks[chunk_id] for chunk_id in dense_ids]
            candidates = index.search(case["query"], top_k=20, candidate_k=20)
            hybrid = candidates[:3]
            reranked = []
            if model is not None:
                rerank_query = expand_regulatory_query(case["query"]) if expand_rerank else case["query"]
                scores = model.predict([[rerank_query, c["text"]] for c in candidates], show_progress_bar=False)
                reranked = [c for _, c in sorted(zip(scores, candidates), key=lambda pair: float(pair[0]), reverse=True)[:3]]
            records.append({"id": case["id"], "dense_hit": passage_hit(dense, case), "hybrid_hit": passage_hit(hybrid, case),
                            "candidate_hit": passage_hit(candidates, case),
                            "rerank_hit": passage_hit(reranked, case) if model is not None else None,
                            "dense_pages": [c["page_number"] for c in dense],
                            "hybrid_pages": [c["page_number"] for c in hybrid],
                            "rerank_pages": [c["page_number"] for c in reranked]})
    finally:
        index.close()
    return {"model": embedding.model_name, "source": source_id,
            "embedding_revision": OFFICIAL_EMBEDDING_REVISION, "reranker_revision": RERANKER_REVISION if rerank else None,
            "chunk_size": chunk_size, "overlap": overlap,
            "source_status": chunks[0]["version_status"], "queries": len(records),
            "dense_hits_at_3": sum(r["dense_hit"] for r in records),
            "hybrid_hits_at_3": sum(r["hybrid_hit"] for r in records),
            "candidate_hits_at_20": sum(r["candidate_hit"] for r in records),
            "rerank_hits_at_3": sum(r["rerank_hit"] for r in records) if model is not None else None,
            "cases": records}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="rbi-digital-lending-2025")
    parser.add_argument("--cases", default="official_retrieval_cases.json")
    parser.add_argument("--rerank", action="store_true", help="Evaluate the CPU cross-encoder on 20 candidates")
    parser.add_argument("--expand-rerank", action="store_true", help="Also expand abbreviations in reranker queries")
    parser.add_argument("--chunk-size", type=int, default=250)
    parser.add_argument("--overlap", type=int, default=30)
    args = parser.parse_args()
    if args.expand_rerank and not args.rerank:
        parser.error("--expand-rerank requires --rerank")
    print(json.dumps(run(args.source, args.cases, args.rerank, args.expand_rerank, args.chunk_size, args.overlap), indent=2))
