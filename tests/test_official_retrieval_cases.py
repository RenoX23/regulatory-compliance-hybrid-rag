"""Check that exploratory retrieval labels exist in the source chunks."""

import json
from pathlib import Path

from src.ingestion.official_snapshots import chunk_source_pages, extract_snapshot


def test_each_case_identifies_a_source_passage() -> None:
    root = Path(__file__).resolve().parent.parent
    cases = json.loads((root / "eval" / "official_retrieval_cases.json").read_text(encoding="utf-8"))
    chunks = chunk_source_pages(extract_snapshot(root / "corpus", "rbi-digital-lending-2025"))
    assert len({case["id"] for case in cases}) == len(cases)
    for case in cases:
        assert any(chunk["page_number"] == case["page"] and case["evidence"].lower() in chunk["text"].lower()
                   for chunk in chunks), case["id"]
