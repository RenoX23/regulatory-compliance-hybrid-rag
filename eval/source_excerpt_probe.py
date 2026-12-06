"""Replay saved source-answer retrievals through the source-excerpt selector."""

import argparse
import json
from pathlib import Path

from src.generation.source_answer import groq_source_generator
from src.generation.source_extract import select_source_excerpts


def main() -> None:
    """Check selected saved cases; printed excerpts may contain private information."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Saved local source-answer evaluation output")
    parser.add_argument("--case", action="append", required=True, help="Case ID; repeat for multiple cases")
    args = parser.parse_args()
    data = json.loads(args.run.read_text(encoding="utf-8"))
    rows = {row["id"]: row for row in data["rows"]}
    if len(rows) != len(data["rows"]) or any(case not in rows for case in args.case):
        parser.error("Unknown or duplicate case IDs in the run")
    for case_id in args.case:
        row = rows[case_id]
        result = select_source_excerpts(row["query"], row["response"]["retrieved_passages"], groq_source_generator)
        print(json.dumps({"id": case_id, **result}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
