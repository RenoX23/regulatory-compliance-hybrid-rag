# Pre-UI audit (in progress)

Reviewed revision: `db76e06`. Review date: 2026-12-04.

## Source and retrieval: FAIL

- The original 2025 digital lending directions PDF is watermarked withdrawn. The separate NBFC snapshot is dated July 2026; later changes and linked annexes remain to be reviewed.
- The first 10 NBFC questions have been inspected during tuning. Hybrid retrieval found 4/5 on each five-question set; reranker variations improved one set while regressing the other. A further 10-case set found 8/10 dense, 9/10 hybrid and 10/10 reranked on pinned model revisions. All cases use one document and were authored by the project contributor. See the NBFC evaluation reports under `eval/reports/`.
- The experimental API exposes retrieved passages with source provenance and optional reranking, but no legal answer. A real-model local smoke test returned HTTP 200 and the expected page for one example. It is not connected to the legacy Streamlit answer workflow and has no evaluated abstention strategy.

## Reliability: INCOMPLETE

- The legacy reranking-disabled path returns unscored passages, and provider selection honors configuration. Complete citation metadata matches do not establish claim support.
- The full local suite passed at the reviewed revision: 60 tests, with two dependency deprecation warnings. The live Gemini provider has not been tested. The current deployed Streamlit version still carries unsupported claims.
- The legacy generation path still uses generated PDF summaries, not official source text. Do not treat its outputs as current legal advice.

## Engineering: INCOMPLETE

- Repository-wide Ruff correctness checks pass under the project configuration, which exempts two legacy Streamlit import rules; this does not imply stricter style rules pass. `mypy src --ignore-missing-imports` passes on 28 source files.
- A Python wheel was built with the official snapshots included. Docker image build was not run because the local Docker daemon was unavailable.
- GitHub Actions passed on revision `75a75f2`; the run for `db76e06` was still in progress at review time. Verify the exact candidate revision before a PASS verdict.

UI design and final deployment are intentionally deferred for owner direction. This audit does not authorize either phase or claim that the backend is complete.
