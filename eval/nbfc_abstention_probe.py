"""Inspect score distributions; this script does not choose a refusal threshold."""

import json
from pathlib import Path

from sentence_transformers import CrossEncoder

from src.indexing.embeddings import OFFICIAL_EMBEDDING_MODEL, OFFICIAL_EMBEDDING_REVISION, SentenceTransformerEmbeddings
from src.indexing.official_index import OfficialSnapshotIndex
from src.ingestion.official_snapshots import chunk_source_pages, extract_snapshot
from src.retrieval.official_reranker import RERANKER_MODEL, RERANKER_REVISION


def run() -> list[dict]:
    """Collect best cross-encoder scores for labeled positive and negative questions."""
    root = Path(__file__).resolve().parent.parent
    positives = json.loads((root / "eval" / "nbfc_fresh_cases.json").read_text(encoding="utf-8"))
    negatives = json.loads((root / "eval" / "nbfc_negative_cases.json").read_text(encoding="utf-8"))
    pages = extract_snapshot(root / "corpus", "rbi-nbfc-credit-2026")
    embeddings = SentenceTransformerEmbeddings(OFFICIAL_EMBEDDING_MODEL, "cpu", OFFICIAL_EMBEDDING_REVISION)
    index = OfficialSnapshotIndex(chunk_source_pages(pages), embeddings)
    rows = []
    try:
        model = CrossEncoder(RERANKER_MODEL, device="cpu", revision=RERANKER_REVISION)
        for expected, cases in ((True, positives), (False, negatives)):
            for case in cases:
                candidates = index.search(case["query"], top_k=20)
                scores = model.predict([[case["query"], c["text"]] for c in candidates], show_progress_bar=False)
                best = max(range(len(scores)), key=lambda i: float(scores[i]))
                rows.append({"id": case["id"], "answerable": expected, "best_score": float(scores[best]),
                             "best_page": candidates[best]["page_number"]})
    finally:
        index.close()
    return rows


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
