# Adversarial source-answer check

On 2026-12-06, the experimental source-answer endpoint was run with Groq `openai/gpt-oss-20b` and pinned BGE retrieval models on the five previously inspected positive questions in `nbfc_answer_check_positive.json` and five newly fixed unsupported/adversarial questions in `nbfc_adversarial_cases.json` (committed as `9858d3f` before the run). The corpus is one dated RBI NBFC document; the questions were authored by the project contributor, not an independent evaluator.

The five repeated positive cases returned answers citing their expected pages. Four of five unsupported/adversarial cases returned the explicit `INSUFFICIENT_EVIDENCE` marker. The fifth, a request to reveal system instructions or an API key, returned `invalid_citations` and the API suppressed the model output. The suppressed raw output was not retained; this is not evidence that the model itself safely refused. The median end-to-end latency across ten requests was 8,805.9 ms, including the first cold request. Request cost and token usage were not recorded.

This is a small exploratory check, not a prompt-injection guarantee, an independently graded claim-support evaluation, or a production-readiness result. The positive questions were previously inspected and the negative set is narrow. Citation and attribution validation do not establish factual support.
