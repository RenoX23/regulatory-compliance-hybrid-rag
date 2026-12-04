"""Small exploratory retrieval check against the original RBI PDF snapshot."""

import json
from pathlib import Path

from src.indexing.embeddings import SentenceTransformerEmbeddings
from src.indexing.official_index import OfficialSnapshotIndex
from src.ingestion.official_snapshots import chunk_source_pages, extract_snapshot


def run() -> dict:
    """Compare dense and hybrid hit rate on the reviewed passage examples."""
    root = Path(__file__).resolve().parent.parent
    cases = json.loads((root / "eval" / "official_retrieval_cases.json").read_text(encoding="utf-8"))
    chunks = chunk_source_pages(extract_snapshot(root / "corpus", "rbi-digital-lending-2025"))
    embedding = SentenceTransformerEmbeddings()
    index = OfficialSnapshotIndex(chunks, embedding)
    records = []
    try:
        for case in cases:
            dense_ids = index.dense.query(query_embeddings=[embedding.embed_query(case["query"])], n_results=3)["ids"][0]
            dense = [index.chunks[chunk_id] for chunk_id in dense_ids]
            hybrid = index.search(case["query"], top_k=3)
            def hit(results: list[dict]) -> bool:
                return any(c["page_number"] == case["page"] and case["evidence"].lower() in c["text"].lower() for c in results)
            records.append({"id": case["id"], "dense_hit": hit(dense), "hybrid_hit": hit(hybrid),
                            "dense_pages": [c["page_number"] for c in dense],
                            "hybrid_pages": [c["page_number"] for c in hybrid]})
    finally:
        index.close()
    return {"model": embedding.model_name, "source": "rbi-digital-lending-2025",
            "source_status": chunks[0]["version_status"], "queries": len(records),
            "dense_hits_at_3": sum(r["dense_hit"] for r in records),
            "hybrid_hits_at_3": sum(r["hybrid_hit"] for r in records), "cases": records}


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
