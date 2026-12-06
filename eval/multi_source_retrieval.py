"""Compare shared-corpus retrieval against the former single-source behavior."""

import json
from pathlib import Path

from src.api import get_official_index


def main() -> None:
    """Report exact source-and-page hits for the fixed comparison questions."""
    cases = json.loads((Path(__file__).parent / "multi_source_cases.json").read_text(encoding="utf-8"))
    shared = get_official_index("all")
    results = []
    for case in cases:
        passages = shared.search(case["query"], top_k=10, candidate_k=20)
        expected = case["expected"]
        shared_hits = [any(p["source_id"] == e["source_id"] and p["page_number"] == e["page"] for p in passages)
                       for e in expected]
        baseline = get_official_index(expected[0]["source_id"]).search(case["query"], top_k=10, candidate_k=20)
        baseline_hits = [any(p["source_id"] == e["source_id"] and p["page_number"] == e["page"] for p in baseline)
                         for e in expected]
        results.append({"id": case["id"], "baseline_hits": baseline_hits, "shared_hits": shared_hits,
                        "shared_results": [{"source_id": p["source_id"], "page": p["page_number"]} for p in passages]})
    print(json.dumps({"top_k": 10, "cases": results}, indent=2))


if __name__ == "__main__":
    main()
