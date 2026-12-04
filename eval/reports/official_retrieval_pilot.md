# Official source retrieval pilot

Run on 2026-12-04 using `python -m eval.official_retrieval` with `BAAI/bge-small-en-v1.5` on CPU. The source was the 24-page original RBI Digital Lending Directions, 2025 PDF recorded in `corpus/manifest.json` (SHA-256 `2dd838cf9bcb58f27bec0c0f5485cf1c764ad238454dea8c9041516375d2321b`). Subsequent inspection found it watermarked **Withdrawn** on all pages, so this is a historical-document retrieval pilot, not an assessment of current regulations.

Five manually selected questions in `eval/official_retrieval_cases.json` each identify a page and a short evidence phrase. A hit requires both in one of the first three retrieved chunks. Pages are physical PDF pages. Chunks are page-bounded, 250 words with 30-word overlap. Hybrid uses BM25 and dense ranks with RRF k=60; no reranker was evaluated.

| Case | Dense hit@3 | Hybrid hit@3 | Dense pages | Hybrid pages |
|---|---|---|---|---|
| DLG cap | yes | yes | 22, 23, 17 | 23, 17, 22 |
| DLG forms | yes | yes | 4, 15, 17 | 4, 17, 15 |
| DLG invocation | yes | no | 4, 15, 18 | 4, 15, 16 |
| Borrower disclosure | yes | yes | 8, 7, 12 | 8, 7, 4 |
| Digital lending definition | yes | yes | 5, 4, 3 | 3, 5, 3 |

Dense: **5/5**; hybrid: **4/5**. This tiny, hand-selected, single-document pilot does not establish general accuracy or statistical superiority. It does not test generation, citations, refusal, legal correctness, or current applicability. The hybrid invocation miss requires investigation on a larger held-out set before selecting or tuning retrieval.

The model identifier was recorded, but the downloaded model revision was not pinned for this run; results may differ if the cached model or dependencies change.
