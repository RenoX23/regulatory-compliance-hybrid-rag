# Pre-interface feature inventory

This inventory compares the legacy Streamlit implementation in `app.py` with the experimental official-source API. It is not a claim that a new interface has been built. The legacy app uses project-generated documents and presents unsupported authenticity, confidence, and benchmark claims.

| Legacy interaction or display | Official-source backend status | Interface requirement |
| --- | --- | --- |
| Free-text question and sample questions | Search and generated answers are available for an explicitly selected source | Keep free text and source-specific examples |
| RBI, SEBI, statutory, or all-regulator filter | Three RBI or SEBI snapshots; search-all returns separate groups, with no statutory source | Show exact source choices and scope; do not label this comprehensive coverage |
| Top-k and reranking controls | `top_k` and optional `rerank` on source search and answer | Retain controls with clear latency and ranking limitations |
| Deterministic, configured, Gemini, and Groq provider selector | Experimental source answers use configured Groq; extractive source search works without generation | Offer source search and configured answer mode; other providers need separate official-source integration and testing |
| Generated answer, citations, passage inspector, page numbers | Experimental summary, verbatim excerpt selection, citation IDs, passages, original source URLs, page links, and version warning | Retain these; make passages easy to inspect and avoid presenting citations as verified claims |
| Grounded badge and confidence percentage | Citation matching only; scores are not calibrated correctness | Replace misleading labels with factual check status and explicit limitations |
| Latency waterfall | Retrieval, generation, and total timing on answer requests | Display measured stages; more granular timings are not currently available |
| Benchmark tab | Small source-specific retrieval and answer pilots in `eval/reports` | Show actual methods, cases, results, failures, and limitations; do not reuse legacy metrics |
| Corpus tab | `GET /experimental/sources` lists selectable source metadata | Show source, issuer, snapshot date, original link, page count, and version warning |
| Architecture tab | Implementation and pilot reports in the repository | Explain the implemented pipeline and its failure modes without production claims |

The official-source backend does not provide legacy statutory coverage, a working provider switch, a calibrated confidence score, or a trustworthy automatic claim-support verdict. No frontend should imply those are available. Scope expansion must use independently sourced documents and evaluation; the number of topics cannot be inferred from the old synthetic corpus.
