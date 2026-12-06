# IndicCompliance: regulatory retrieval prototype

IndicCompliance is a regulatory research prototype that combines dense search, BM25, reciprocal rank fusion, optional reranking, and source-linked answers. The web interface supports dated official RBI and SEBI snapshots as well as the original demonstration corpus. It is a research and portfolio project, not a tool for making compliance decisions.

## Current limitations

- The existing Streamlit application and API still use **project-generated summaries rendered as PDFs**, not the official source snapshots. Their page numbers refer to those generated PDFs. Do not rely on the app's claims that its corpus is authentic or its answers legally verified.
- The historical benchmark report uses heuristic measures, including word overlap labeled as faithfulness and a nonstandard reciprocal-rank calculation. Its pass labels and displayed metrics are not evidence of production accuracy or zero hallucinations.
- Citation matching checks whether a citation string matches retrieved metadata. It does not check whether a claim is supported by the source.
- With reranking disabled, the legacy API returns retrieved passages only; RRF scores are not calibrated answer confidence.
- The official source snapshots use a separate index from the legacy Streamlit answer pipeline. The new web interface offers both paths. A snapshot's date and regulated-entity scope matter; subsequent changes may apply.
- The API exposes `/experimental/source-search` for passage retrieval from separately selected RBI NBFC, RBI commercial-bank, and SEBI surveillance snapshots. Small pilots have missed relevant passages. It returns no legal answer, does not assess whether evidence is sufficient, and is not a production service.
- Retrieved passages include the original document URL and a page link. The score probe found overlap between answerable and out-of-scope questions, so the source-search endpoint does not use a score-based refusal threshold.
- Source search optionally accepts `"rerank": true`; CPU reranking is much slower, and neither ranking method verifies a claim.
- `/experimental/source-answer` can generate source-referenced answers with a configured Groq key. Citation IDs and certain named-source attributions are checked, but these checks do not prove claims. Cited answers have misrepresented an obligation and a trading-window period; see `eval/reports/bank_answer_pilot.md` and `eval/reports/sebi_answer_pilot.md`. Two attempted mitigations failed (`eval/reports/answer_mitigation_check.md`). A failed attribution check is retried once, which can increase latency and provider cost. Answers require human review.
- `/experimental/source-excerpts` selects quoted passages with Groq and rejects quotes that do not match the retrieved source text ignoring whitespace and capitalization; it returns the original source wording. This does not ensure that a quote is complete, relevant, or current. The full retrieved passages are also returned for review. The small pilot and its failures are documented in `eval/reports/source_excerpt_pilot.md`.

## Source-backed retrieval pilot

The [`corpus/`](corpus/) manifest records official RBI source URLs, hashes, dates, and version warnings. The original 2025 digital lending directions are watermarked **Withdrawn** and are retained for historical research. A newer NBFC credit-facilities snapshot is dated July 2026; linked annexes and later amendments require review.

In a small five-question pilot over the withdrawn historical PDF, dense search retrieved the specified source passage in the top three for 5/5 questions; hybrid retrieval did so for 4/5. This is not a representative accuracy benchmark. See the [pilot report](eval/reports/official_retrieval_pilot.md) for cases, method, and limitations.

`GET /experimental/sources` lists the snapshots selectable by the source-search and source-answer APIs. `/experimental/source-search-all` searches each source separately and groups results by source; generated answers still use one selected snapshot per request. The [feature inventory](docs/feature-parity.md) identifies differences from the existing Streamlit interface.

## Run locally

Requires Python 3.10 or later and model files for embeddings and reranking. The first run may download models and take time.

```bash
python -m venv .venv
# Activate the environment for your shell, then:
pip install -r requirements.txt
python -m src.run_indexing
uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`. The interface supports light and dark themes; it follows the system preference until a theme is selected and remembers that selection in the browser. The official-source answer mode requires `GROQ_API_KEY` in the environment or an ignored `.env` file. The demo corpus can run without an API key using the offline passages provider. The old Streamlit UI can still be started with `streamlit run app.py`; it uses the generated-corpus demo and contains outdated claims, so use the new interface instead.

To inspect the source snapshots and run the exploratory retrieval check:

```bash
python corpus/verify.py
python -m eval.official_retrieval
```

For tests, install development dependencies with `pip install -e ".[dev]"`, then run `python -m pytest tests/ -v`. The FastAPI service can be started with `uvicorn src.api:app --port 8000`.

The deterministic generator is the default. Cloud providers require explicit configuration and credentials; `OUTBOUND_TIMEOUT_SECONDS` sets their request timeout (30 seconds by default).

For the official-source Groq answer path, the service logs model name and token counts at INFO level when usage is returned by the provider; it does not log prompts in that usage event. Provider cost depends on current pricing and is not calculated by the service.

To evaluate the experimental official-source answer path, configure `GROQ_API_KEY` in your shell or an ignored `.env` file, then run `python -m eval.source_answer_run --output eval/local-answer-run.json`. The runner makes live model requests, may incur provider charges, and requires manual review of claim support. Never commit credentials or evaluation outputs containing private questions.

## Project layout

- `src/ingestion/`, `src/indexing/`, `src/retrieval/`, `src/generation/`: ingestion, search, fusion, and generation.
- `corpus/`: official source snapshots and provenance, separate from the legacy demo corpus.
- `eval/`: evaluation datasets, runners, and reports.
- `tests/`: unit and integration tests; `app.py`: legacy Streamlit UI.
- [DELIVERY.md](DELIVERY.md): improvement phases and review expectations.
