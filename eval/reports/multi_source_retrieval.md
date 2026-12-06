# Cross-document retrieval check

On 2026-12-06, the eight-document official corpus was indexed using the project's pinned BGE embeddings, BM25, and reciprocal rank fusion. Three contributor-authored questions, committed in `eval/multi_source_cases.json` before the run, each specify a target page in two documents. The comparison uses top 10 passages without reranking. The single-document baseline selects the first expected document and therefore cannot retrieve the second document.

| Question | Single-document baseline | Shared index |
| --- | --- | --- |
| Digital-loan cooling period | 1 / 2 labeled pages | 2 / 2 |
| Trading-window period | 1 / 2 | 2 / 2 |
| Structured digital database | 1 / 2 | 1 / 2 |

The shared index found both labeled pages for 2 of 3 cases. For the database question it returned the expected FAQ page and the regulations document, but not the labeled regulations page. For the trading-window question the second target appeared at rank 7, so a top-three context would not include both labeled pages. A hit checks document ID and PDF page; it does not establish passage relevance or answer correctness. These cases are few, contributor-authored, and not independently reviewed.

Run `python -m eval.multi_source_retrieval` after installing requirements and obtaining the pinned model files. The shared index is built in memory on first use, which took several minutes in this local CPU run along with the baseline indexes. Exact per-index build time was not captured.

A separate live Groq check of the cooling-period comparison returned HTTP 200 and cited the labeled bank page 22 and NBFC page 18. The answer correctly stated the common one-day minimum as shown in those retrieved passages. The full cold request took 109.19 seconds on the local CPU, including index construction. This single observed response is not a measure of overall answer accuracy. Token usage and request cost were not captured.

After adding a per-document embedding cache, the same question in a fresh local process with the cache prepared returned HTTP 200 in 14.70 seconds and cited the same two pages. These are single samples taken at different times, not a controlled latency benchmark or deployment guarantee. In a separate cached process, imports and index construction took 15.45 seconds and retrieval took 0.26 seconds. The three-case retrieval comparison was rerun with cached vectors and produced the same labeled-page hits as above. The container configuration now prepares the cache at image build time; the Docker build could not be checked locally because the daemon was unavailable.
