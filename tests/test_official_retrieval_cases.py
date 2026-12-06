"""Check that exploratory retrieval labels exist in the source chunks."""

import json
from pathlib import Path

import pytest

from eval.official_retrieval import passage_hit
from src.ingestion.official_snapshots import chunk_source_pages, extract_snapshot


@pytest.mark.parametrize(("filename", "source_id"), [
    ("official_retrieval_cases.json", "rbi-digital-lending-2025"),
    ("nbfc_retrieval_cases.json", "rbi-nbfc-credit-2026"),
    ("nbfc_holdout_cases.json", "rbi-nbfc-credit-2026"),
    ("nbfc_fresh_cases.json", "rbi-nbfc-credit-2026"),
    ("nbfc_answer_check_positive.json", "rbi-nbfc-credit-2026"),
    ("bank_retrieval_cases.json", "rbi-commercial-bank-credit-2026"),
    ("sebi_retrieval_cases.json", "sebi-surveillance-2026"),
])
def test_each_case_identifies_a_source_passage(filename: str, source_id: str) -> None:
    root = Path(__file__).resolve().parent.parent
    cases = json.loads((root / "eval" / filename).read_text(encoding="utf-8"))
    chunks = chunk_source_pages(extract_snapshot(root / "corpus", source_id))
    assert len({case["id"] for case in cases}) == len(cases)
    for case in cases:
        assert any(chunk["page_number"] == case["page"] and case["evidence"].lower() in chunk["text"].lower()
                   for chunk in chunks), case["id"]


def test_withdrawn_snapshot_is_labeled_as_such() -> None:
    root = Path(__file__).resolve().parent.parent
    pages = extract_snapshot(root / "corpus", "rbi-digital-lending-2025")
    assert all(page["version_status"] == "withdrawn" for page in pages)
    assert all("Withdrawn" in page["text"] for page in pages)


def test_hit_requires_both_correct_page_and_passage() -> None:
    case = {"page": 4, "evidence": "required phrase"}
    assert not passage_hit([{"page_number": 4, "text": "other text"}], case)
    assert not passage_hit([{"page_number": 5, "text": "required phrase"}], case)
    assert passage_hit([{"page_number": 4, "text": "Required phrase appears"}], case)


def test_negative_probe_cases_are_distinct_from_positive_questions() -> None:
    root = Path(__file__).resolve().parent.parent
    negative = json.loads((root / "eval" / "nbfc_negative_cases.json").read_text(encoding="utf-8"))
    positive = json.loads((root / "eval" / "nbfc_fresh_cases.json").read_text(encoding="utf-8"))
    assert len(negative) == 10
    assert len({item["id"] for item in negative}) == len(negative)
    assert not {item["query"] for item in negative} & {item["query"] for item in positive}
