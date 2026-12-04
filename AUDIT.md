# Pre-UI audit (in progress)

Reviewed revision: `0c2c826`. Review date: 2026-12-04.

## Source and retrieval: FAIL

- The original 2025 digital lending directions PDF is watermarked withdrawn. The separate NBFC snapshot is dated July 2026; later changes and linked annexes remain to be reviewed.
- The 10 exploratory NBFC questions are from one document and have been inspected during tuning. Hybrid retrieval found 4/5 on each set; reranker variations improved one set while regressing the other. There is no fresh, representative held-out evaluation supporting deployment. See `eval/reports/nbfc_abbreviation_experiment.md` and `eval/reports/nbfc_reranker_experiment.md`.
- The experimental API exposes retrieved passages with source provenance and no legal answer. It is not connected to the legacy Streamlit answer workflow and has no evaluated abstention strategy.

## Reliability: INCOMPLETE

- The legacy reranking-disabled path returns unscored passages, and provider selection honors configuration. Complete citation metadata matches do not establish claim support.
- The full local suite passed at the reviewed revision: 51 tests, with two dependency deprecation warnings. The live Gemini provider has not been tested. The current deployed Streamlit version still carries unsupported claims.
- The legacy generation path still uses generated PDF summaries, not official source text. Do not treat its outputs as current legal advice.

## Engineering: INCOMPLETE

- The source-backed subset passes focused Ruff checks; a repository-wide run reported 268 findings. Mypy reported errors, including legacy Chroma/PyMuPDF typing and integration issues. These are not a clean quality gate.
- A Python wheel was built with the official snapshots included. Docker image build was not run because the local Docker daemon was unavailable.
- GitHub Actions passed on revision `724a2da`; the run for `0c2c826` was still in progress at review time. Verify the exact candidate revision before a PASS verdict.

UI design and final deployment are intentionally deferred for owner direction. This audit does not authorize either phase or claim that the backend is complete.
