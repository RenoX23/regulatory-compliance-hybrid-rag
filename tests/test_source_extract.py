"""Source excerpts must be literal, cited and bounded."""

import json

from src.generation.source_extract import select_source_excerpts


SOURCE = {"text": "The bank shall formulate a loan policy with board approval within prudential guidelines.",
          "page_number": 103, "source_url": "https://example.org/doc.pdf", "version_status": "dated"}


def test_exact_excerpt_is_returned_with_provenance():
    output = json.dumps({"selections": [{"id": "S1", "quote": SOURCE["text"]}]})
    result = select_source_excerpts("What must the bank do?", [SOURCE], lambda *_: output)
    assert result["status"] == "excerpts"
    assert result["excerpts"][0]["page"] == 103


def test_paraphrase_or_unknown_citation_is_suppressed():
    for source_id, quote in [("S1", "The NBFC shall formulate a loan policy with board approval"),
                             ("S2", SOURCE["text"])]:
        output = json.dumps({"selections": [{"id": source_id, "quote": quote}]})
        assert select_source_excerpts("Question?", [SOURCE], lambda *_: output)["status"] == "invalid_excerpts"


def test_case_difference_returns_original_source_text():
    output = json.dumps({"selections": [{"id": "S1", "quote": SOURCE["text"].upper()}]})
    result = select_source_excerpts("Question?", [SOURCE], lambda *_: output)
    assert result["excerpts"][0]["text"] == SOURCE["text"]


def test_empty_malformed_and_unsupported_selections_fail_closed():
    assert select_source_excerpts("Question?", [], lambda *_: "unused")["status"] == "insufficient_evidence"
    for output in ("not json", '{"selections": []}', '{"selections": [null]}'):
        assert select_source_excerpts("Question?", [SOURCE], lambda *_: output)["status"] == "invalid_excerpts"
    assert select_source_excerpts("Question?", [SOURCE], lambda *_: "INSUFFICIENT_EVIDENCE")["status"] == "insufficient_evidence"


def test_incomplete_excerpt_without_sentence_ending_is_suppressed():
    output = json.dumps({"selections": [{"id": "S1", "quote": "The bank shall formulate a loan policy with board approval"}]})
    assert select_source_excerpts("Question?", [SOURCE], lambda *_: output)["status"] == "invalid_excerpts"
