# Source-answer pilot

On 2026-12-06 the experimental endpoint was evaluated on ten contributor-authored answerable NBFC questions and ten out-of-scope questions with Groq `openai/gpt-oss-20b`, temperature 0, and up to 1,024 output tokens. The system used the pinned BGE embedding and reranker with 20 candidates, and returned three passages for generation. The original questions are in `nbfc_fresh_cases.json` and `nbfc_negative_cases.json`; outputs are stored locally in an ignored file for review.

| Observation | Result |
|---|---:|
| Answerable questions returning an answer with accepted citation IDs | 6/10 |
| Answerable questions suppressed for invalid or missing citation IDs | 4/10 |
| Out-of-scope questions returning explicit insufficient evidence | 9/10 |
| Out-of-scope questions suppressed for invalid or missing citation IDs | 1/10 |
| Median end-to-end latency, including first cold request | 8,652.8 ms |

Manual inspection identified an incorrect expansion of DLG as “Default-Linked Guarantee” in one returned answer, despite its citation ID matching a retrieved passage. Another answer described its source as a different RBI directions document. These are factual/source-attribution errors; citation-ID matching does not establish claim support. Invalid-citation outputs are not retained by the API, so their underlying cause was not assessed.

This small, single-document pilot is not representative. Provider model aliases and results can change; a provider request and 20-case evaluation were run but request cost was not recorded. The gate for reliable generated answers **fails**. No claim of production accuracy, faithfulness, or safe refusal is justified.

## Follow-up after citation-format changes

The same 20 questions were rerun after normalizing full-width citation brackets and refusal markers. All ten answerable cases returned an answer with accepted citation IDs; all ten out-of-scope cases returned the explicit refusal marker. Median end-to-end latency was 8,671.3 ms, including the first cold request. These are repeat measurements on previously inspected cases, not a held-out result.

Manual review found a remaining source-attribution error in the DLG capital answer: it attributed the requirement to a different directions document, although the cited passage came from the NBFC Credit Facilities snapshot. A later prompt change delegates source naming to backend metadata. Citation checks do not validate attribution or claim support, so the answer-quality gate remains **FAIL** pending further review and independent cases.

A subsequent single-case live retry of that DLG capital question returned HTTP 200, stated the deduction without naming a directions document, and included the correct source title and page 27 from backend metadata. This is a targeted retry on an already inspected question, not evidence that attribution errors have been eliminated generally.
