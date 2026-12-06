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


def test_fullwidth_citations_and_explained_refusal():
    source = {"text": "source text", "page_number": 4, "source_url": "https://example.org/doc.pdf", "version_status": "dated"}
    result = generate_source_answer("Question?", [source], lambda system, prompt: "Finding 【S1】")
    assert result["answer"] == "Finding [S1]"
    assert generate_source_answer("Question?", [source], lambda system, prompt: "Finding 【S2】")["status"] == "invalid_citations"
    refusal = generate_source_answer("Question?", [source], lambda system, prompt: "INSUFFICIENT_EVIDENCE\nNo relevant passage.")
    assert refusal["answer"] == "INSUFFICIENT_EVIDENCE"


def test_whitespace_citations_are_normalized_and_validated():
    source = {"text": "source text", "page_number": 4, "source_url": "https://example.org/doc.pdf", "version_status": "dated"}
    result = generate_source_answer("Question?", [source], lambda *_: "Finding [ S1 ]")
    assert result["answer"] == "Finding [S1]"
    assert result["citations"][0]["page"] == 4
    assert generate_source_answer("Question?", [source], lambda *_: "Finding [S1] [ S2]")["status"] == "invalid_citations"


def test_unverified_named_directions_are_suppressed():
    source = {"text": "A reference to other directions", "page_number": 4,
              "source_url": "https://example.org/doc.pdf", "version_status": "dated"}
    output = "According to the Other Regulatory Directions, the rule applies. [S1]"
    result = generate_source_answer("Question?", [source], lambda system, prompt: output)
    assert result["status"] == "invalid_attribution"
    assert result["citations"] == []


def test_invalid_attribution_is_retried_once():
    source = {"text": "source text", "page_number": 4, "source_url": "https://example.org/doc.pdf", "version_status": "dated"}
    calls = []
    def generate(system, prompt):
        calls.append(system)
        return "According to Other Directions, a rule applies. [S1]" if len(calls) == 1 else "A rule applies. [S1]"
    result = generate_source_answer("Question?", [source], generate)
    assert result["status"] == "answer"
    assert len(calls) == 2


def test_matching_named_source_is_not_suppressed():
    source = {"text": "source text", "page_number": 4, "source_url": "https://example.org/doc.pdf",
              "version_status": "dated", "title": "Reserve Bank of India (NBFC - Credit Facilities) Directions, 2025"}
    output = "According to the Reserve Bank of India (NBFC – Credit Facilities) Directions, a rule applies. [S1]"
    assert generate_source_answer("Question?", [source], lambda system, prompt: output)["status"] == "answer"


def test_provider_logs_token_counts_without_prompt(monkeypatch, caplog):
    import logging
    from types import SimpleNamespace
    from unittest.mock import Mock

    import groq
    from src.config import settings
    from src.generation.source_answer import groq_source_generator

    response = SimpleNamespace(usage=SimpleNamespace(prompt_tokens=12, completion_tokens=4),
                               choices=[SimpleNamespace(message=SimpleNamespace(content="Answer [S1]"))])
    client = Mock()
    client.chat.completions.create.return_value = response
    monkeypatch.setattr(groq, "Groq", lambda **kwargs: client)
    monkeypatch.setattr(settings, "GROQ_API_KEY", "test-secret")
    with caplog.at_level(logging.INFO, logger="src.generation.source_answer"):
        assert groq_source_generator("system", "private prompt") == "Answer [S1]"
    assert "prompt_tokens=12" in caplog.text
    assert "private prompt" not in caplog.text
    assert "test-secret" not in caplog.text
