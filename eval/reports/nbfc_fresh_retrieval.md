# Additional NBFC retrieval check

Run 2026-12-04 against the dated RBI NBFC snapshot using the ten cases committed as `009211d` before this run. Questions and relevance labels were authored and checked against one document by the project contributor, not independently reviewed. The set does not cover unanswerable questions or other documents.

`BAAI/bge-small-en-v1.5` on CPU produced 250-word page-bounded chunks with 30-word overlap. Hybrid combined dense and BM25 ranks with RRF k=60 and DLG abbreviation expansion in the sparse query. `BAAI/bge-reranker-base` reranked the first 20 hybrid candidates using the original question. Model revisions were not pinned.

| Method | Expected passage in top 3 |
|---|---:|
| Dense | 8/10 |
| Hybrid | 9/10 |
| Hybrid plus reranker | 10/10 |

All 10 expected passages appeared among the first 20 hybrid candidates. Hybrid's top-three miss was the DLA reporting portal question, whose labeled evidence appeared in the reranked top three. The hit criterion requires the labeled phrase on the labeled physical PDF page. It does not verify an answer, legal applicability, relevance of other passages, or refusal. Results on this small authored set do not establish general accuracy; earlier checked sets include reranker regressions.

Reproduce with `python -m eval.official_retrieval --source rbi-nbfc-credit-2026 --cases nbfc_fresh_cases.json --rerank`. Subsequent changes to models, dependencies, source files, or configuration may change results.
