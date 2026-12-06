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
    parser.add_argument("--source", choices=[
        "all", "rbi-nbfc-credit-2026", "rbi-commercial-bank-credit-2026", "sebi-surveillance-2026",
        "sebi-pit-regulations-2025", "sebi-pit-faq-2026", "rbi-nbfc-faq-2026",
        "rbi-floating-loan-faq-2025", "rbi-financial-awareness-2024",
    ], default="rbi-nbfc-credit-2026")
    parser.add_argument("--no-rerank", action="store_true", help="Use hybrid retrieval without cross-encoder reranking")
    parser.add_argument("--interval", type=float, default=0, help="Seconds to wait between requests")
    args = parser.parse_args()
    if not settings.GROQ_API_KEY:
        parser.error("GROQ_API_KEY must be configured before running live evaluation")
    if args.interval < 0 or args.interval > 120:
        parser.error("--interval must be between 0 and 120 seconds")
    if args.output.exists():
        parser.error("Output file already exists")
    root = Path(__file__).resolve().parent
    positive = json.loads((root / args.positive_cases).read_text(encoding="utf-8"))
    negative = json.loads((root / args.negative_cases).read_text(encoding="utf-8"))
    result = {"model": settings.GROQ_MODEL, "temperature": 0.0, "max_output_tokens": 1024, "seed": None,
              "system_prompt": SOURCE_SYSTEM_PROMPT, "embedding_revision": OFFICIAL_EMBEDDING_REVISION,
              "reranker_revision": RERANKER_REVISION if not args.no_rerank else None,
              "source": args.source, "rerank": not args.no_rerank, "rows": [], "run_status": "in_progress",
              "note": "Manual review required; citation-ID matches do not establish claim support."}
    with args.output.open("x", encoding="utf-8") as output, TestClient(app) as client:
        def save() -> None:
            output.seek(0)
            json.dump(result, output, indent=2, ensure_ascii=False)
            output.truncate()
            output.flush()

        save()
        for answerable, cases in ((True, positive), (False, negative)):
            for case in cases:
                if result["rows"] and args.interval:
                    time.sleep(args.interval)
                start = time.perf_counter()
                response = client.post("/experimental/source-answer", json={"query": case["query"], "rerank": not args.no_rerank, "source_id": args.source})
                if response.status_code != 200:
                    result["run_status"] = "failed"
                    result["failure"] = {"case_id": case["id"], "http_status": response.status_code}
                    save()
                    raise RuntimeError(f"Evaluation stopped at {case['id']}: HTTP {response.status_code}")
                result["rows"].append({"id": case["id"], "query": case["query"], "expected_answerable": answerable,
                             "expected_page": case.get("page"), "expected_evidence": case.get("evidence"),
                             "http_status": response.status_code, "response": response.json(),
                             "latency_ms": round((time.perf_counter() - start) * 1000, 2),
                             "manual_claim_support": None})
                save()
        result["run_status"] = "complete"
        save()


if __name__ == "__main__":
    main()
