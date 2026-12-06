"""Tests for source answer failure handling and citation mapping."""

from src.generation.source_answer import generate_source_answer


def test_answer_maps_citations_to_retrieved_source():
    source = {"text": "source text", "page_number": 4, "source_url": "https://example.org/doc.pdf", "version_status": "dated"}
    response = generate_source_answer("Question?", [source], lambda system, prompt: "Finding [S1]")
    assert response["status"] == "answer"
    assert response["citations"][0]["page"] == 4
    assert response["support_verified"] is False


def test_missing_and_hallucinated_citations_are_not_returned():
    source = {"text": "source text", "page_number": 4, "source_url": "https://example.org/doc.pdf", "version_status": "dated"}
    for output in ("No citation", "Wrong [S2]", ""):
        assert generate_source_answer("Question?", [source], lambda system, prompt: output)["status"] == "invalid_citations"
    assert generate_source_answer("Question?", [], lambda system, prompt: "unused")["status"] == "insufficient_evidence"
    assert generate_source_answer("Question?", [source], lambda system, prompt: "INSUFFICIENT_EVIDENCE")["status"] == "insufficient_evidence"
