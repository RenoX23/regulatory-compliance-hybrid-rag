# SEBI surveillance retrieval pilot

The SEBI Master Circular on Surveillance of Securities Market snapshot updated May 15, 2026 has 38 pages and is recorded with its source URL and SHA-256 in `corpus/manifest.json`. Its coverage does not represent all SEBI regulation, and later changes require review.

On 2026-12-06, four contributor-authored questions in `eval/sebi_retrieval_cases.json` were run against 250-word page-bounded chunks with 30-word overlap, using pinned BGE embeddings and reranker. At top three, dense retrieval located the labeled passage for 2/4 cases, hybrid for 4/4, and hybrid with cross-encoder reranking for 3/4. All four labeled passages were present among the 20 hybrid candidates. The reranker missed the labeled page for the question about who is restricted during a trading-window closure. Alternative relevant text can exist outside the labeled passage; these results describe this narrow hit criterion and are not a general accuracy estimate.

Reproduce with `python -m eval.official_retrieval --source sebi-surveillance-2026 --cases sebi_retrieval_cases.json --rerank`. The cases were created from this same document by a project contributor, and the small sample does not establish legal or answer accuracy.
