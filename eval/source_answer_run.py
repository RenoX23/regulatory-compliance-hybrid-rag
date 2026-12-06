"""Collect source-answer outputs for manual support and refusal evaluation."""

import argparse
import json
import time
from pathlib import Path

from fastapi.testclient import TestClient

from src.api import app
from src.config import settings
from src.generation.source_prompt import SOURCE_SYSTEM_PROMPT
from src.indexing.embeddings import OFFICIAL_EMBEDDING_REVISION
from src.retrieval.official_reranker import RERANKER_REVISION


def main() -> None:
    """Run fixed positive and negative cases and write a reviewable result file."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="New output file; existing files are not overwritten")
    parser.add_argument("--positive-cases", default="nbfc_fresh_cases.json")
    parser.add_argument("--negative-cases", default="nbfc_negative_cases.json")
    parser.add_argument("--source", choices=["rbi-nbfc-credit-2026", "rbi-commercial-bank-credit-2026"], default="rbi-nbfc-credit-2026")
    args = parser.parse_args()
    if not settings.GROQ_API_KEY:
        parser.error("GROQ_API_KEY must be configured before running live evaluation")
    if args.output.exists():
        parser.error("Output file already exists")
    root = Path(__file__).resolve().parent
    positive = json.loads((root / args.positive_cases).read_text(encoding="utf-8"))
    negative = json.loads((root / args.negative_cases).read_text(encoding="utf-8"))
    rows = []
    with TestClient(app) as client:
        for answerable, cases in ((True, positive), (False, negative)):
            for case in cases:
                start = time.perf_counter()
                response = client.post("/experimental/source-answer", json={"query": case["query"], "rerank": True, "source_id": args.source})
                if response.status_code != 200:
                    raise RuntimeError(f"Evaluation stopped at {case['id']}: HTTP {response.status_code}")
                rows.append({"id": case["id"], "query": case["query"], "expected_answerable": answerable,
                             "expected_page": case.get("page"), "expected_evidence": case.get("evidence"),
                             "http_status": response.status_code, "response": response.json(),
                             "latency_ms": round((time.perf_counter() - start) * 1000, 2),
                             "manual_claim_support": None})
    result = {"model": settings.GROQ_MODEL, "temperature": 0.0, "max_output_tokens": 1024, "seed": None,
              "system_prompt": SOURCE_SYSTEM_PROMPT, "embedding_revision": OFFICIAL_EMBEDDING_REVISION,
              "reranker_revision": RERANKER_REVISION,
              "source": args.source, "rows": rows,
              "note": "Manual review required; citation-ID matches do not establish claim support."}
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
