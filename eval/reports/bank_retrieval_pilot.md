# Commercial-bank source retrieval pilot

On 2026-12-06, the pinned BGE embedding model and reranker were evaluated on four contributor-authored passage questions from the RBI commercial-bank credit-facilities snapshot updated 1 October 2026. The file SHA-256 and version details are in `corpus/manifest.json`.

Dense retrieval and hybrid retrieval each returned the labeled passage in the top three for 4/4 cases; reranking did so for 3/4. All four labeled passages were in the top 20 hybrid candidates. A hit requires the expected phrase on the labeled physical PDF page. The reranker regression means it is optional, not a proven universal improvement.

The questions were selected by the project contributor from a single document; this pilot does not establish general retrieval accuracy, claim support, refusal quality, or current legal applicability. Linked annexes and other applicable sources are not included. Reproduce with `python -m eval.official_retrieval --source rbi-commercial-bank-credit-2026 --cases bank_retrieval_cases.json --rerank`.

A separate single-case live Groq check through the source-answer endpoint returned an answer citing page 22 for the cooling-off question. This is a smoke test on an already inspected case, not a bank answer-quality or refusal evaluation.
