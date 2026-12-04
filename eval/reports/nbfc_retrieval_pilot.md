# NBFC snapshot retrieval pilot

Run 2026-12-04 with `python -m eval.official_retrieval --source rbi-nbfc-credit-2026 --cases nbfc_retrieval_cases.json`, using `BAAI/bge-small-en-v1.5` on CPU and the July 2026 RBI NBFC credit directions snapshot (SHA-256 `0b5f49f8de6cc832e17de1298fd705764c907b819d9e2db97b4af3b909b5ccb7`). The model revision was not pinned. Later amendments and applicability require review.

Five manually selected passage checks use page-bounded 250-word chunks with 30-word overlap. A hit requires the expected evidence phrase on the expected page in the top three. Hybrid uses dense and BM25 ranks with RRF k=60; no reranker was evaluated.

| Case | Dense hit@3 | Hybrid hit@3 | Dense pages | Hybrid pages |
|---|---|---|---|---|
| DLG cap | no | no | 25, 25, 7 | 7, 25, 25 |
| DLG invocation | no | no | 7, 23, 17 | 7, 23, 17 |
| Data storage | yes | yes | 20, 21, 16 | 20, 21, 22 |
| Complaints | yes | yes | 19, 16, 8 | 19, 16, 14 |
| Credit limit | yes | yes | 16, 30, 43 | 16, 36, 29 |

Both methods: **3/5**. This is an exploratory single-document set, not a representative evaluation. DLG cap and invocation misses prevent treating this configuration as ready for use. The test does not assess generation, claim support, refusal, legal correctness, or current applicability.
