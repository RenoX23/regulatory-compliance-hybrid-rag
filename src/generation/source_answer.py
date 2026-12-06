"""Source-backed generation with explicit citation-reference validation."""

import re
import logging
import unicodedata
from collections.abc import Callable
from typing import Any

from src.generation.source_prompt import SOURCE_SYSTEM_PROMPT, build_source_prompt

logger = logging.getLogger(__name__)


def generate_source_answer(query: str, passages: list[dict[str, Any]], generate: Callable[[str, str], str]) -> dict[str, Any]:
    """Generate an answer, refusing outputs without valid source references."""
    if not passages:
        return {"status": "insufficient_evidence", "answer": "INSUFFICIENT_EVIDENCE", "citations": []}
    prompt = build_source_prompt(query, passages)
    result = validate_source_answer(generate(SOURCE_SYSTEM_PROMPT, prompt), passages)
    if result["status"] == "invalid_attribution":
        retry_system = SOURCE_SYSTEM_PROMPT + "\nDo not name any directions, laws, or documents in the answer."
        result = validate_source_answer(generate(retry_system, prompt), passages)
    return result


def validate_source_answer(answer: str, passages: list[dict[str, Any]]) -> dict[str, Any]:
    """Check citation IDs and selected attribution patterns, without verifying claims."""
    answer = answer.strip()
    if re.match(r"^INSUFFICIENT_EVIDENCE(?:\s|$|[.:])", answer):
        return {"status": "insufficient_evidence", "answer": "INSUFFICIENT_EVIDENCE", "citations": []}
    answer = re.sub(r"【(S\d+)】", r"[\1]", answer)
    answer = re.sub(r"\[\s*[Ss]\s*(\d+)\s*\]", r"[S\1]", answer)
    references = re.findall(r"\[S(\d+)\]", answer)
    source_tags = re.findall(r"\[\s*S[^\]]*\]", answer, flags=re.IGNORECASE)
    if (not answer or not references or len(source_tags) != len(references)
            or any(int(ref) < 1 or int(ref) > len(passages) for ref in references)):
        return {"status": "invalid_citations", "answer": "Unable to provide an answer with valid source references.", "citations": []}
    attributions = re.findall(r"\b(?:according to|stated in|specified in)\b[^\n]{0,200}?\bdirections\b", answer, re.IGNORECASE)
    def normalized(value: str) -> str:
        return "".join(character for character in unicodedata.normalize("NFKC", value).casefold() if character.isalnum())
    titles = [normalized(re.sub(r"\s*,?\s*\d{4}\s*$", "", str(passages[int(ref) - 1].get("title", "")))) for ref in references]
    if any(not any(title and title in normalized(attribution) for title in titles) for attribution in attributions):
        return {"status": "invalid_attribution", "answer": "Unable to verify the answer's document attribution.", "citations": []}
    citations = []
    for ref in dict.fromkeys(references):
        passage = passages[int(ref) - 1]
        citations.append({"id": f"S{ref}", "title": passage.get("title", ""), "source_url": passage["source_url"], "page": passage["page_number"],
                          "version_status": passage["version_status"]})
    return {"status": "answer", "answer": answer, "citations": citations,
            "support_verified": False}


def groq_source_generator(system: str, prompt: str) -> str:
    """Generate with the configured Groq model and bounded request timeout."""
    from groq import Groq

    from src.config import settings

    if not settings.GROQ_API_KEY:
        raise ValueError("GROQ_API_KEY is not configured")
    client = Groq(api_key=settings.GROQ_API_KEY, timeout=settings.OUTBOUND_TIMEOUT_SECONDS)
    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": prompt}],
        temperature=0.0, max_tokens=1024,
    )
    if response.usage is not None:
        logger.info("source_answer_usage model=%s prompt_tokens=%s completion_tokens=%s",
                    settings.GROQ_MODEL, response.usage.prompt_tokens, response.usage.completion_tokens)
    return response.choices[0].message.content or ""
