# Pre-UI audit (in progress)

Reviewed revision: `900282a`. Review date: 2026-12-06.

## Source and retrieval: scoped prototype

- The original 2025 digital lending directions PDF is watermarked withdrawn. The RBI source page was checked on 2026-12-06 and identified the NBFC snapshot as updated July 15, 2026. Linked annexes and other applicable instruments are not included.
- The first 10 NBFC questions have been inspected during tuning. Hybrid retrieval found 4/5 on each five-question set; reranker variations improved one set while regressing the other. A further 10-case set found 8/10 dense, 9/10 hybrid and 10/10 reranked on pinned model revisions. All cases use one document and were authored by the project contributor. See the NBFC evaluation reports under `eval/reports/`.
- The experimental API exposes retrieved passages with source provenance, page links and optional reranking, but no legal answer. A real-model local smoke test returned HTTP 200 and the expected page for one example. It is not connected to the legacy Streamlit answer workflow. Automated answer generation and score-based refusal are excluded from this source-first scope: the 20-question score probe found overlapping positive and negative scores.

## Reliability: INCOMPLETE

- The legacy reranking-disabled path returns unscored passages, and provider selection honors configuration. Complete citation metadata matches do not establish claim support.
- The full local suite passed at the preceding revision `71a93ad`: 64 tests, with two dependency deprecation warnings. After the page-link change, five focused API tests, Ruff and mypy passed. The live Gemini provider has not been tested. The current deployed Streamlit version still carries unsupported claims.
- The legacy generation path still uses generated PDF summaries, not official source text. Do not treat its outputs as current legal advice.

## Engineering: INCOMPLETE

- Repository-wide Ruff correctness checks pass under the project configuration, which exempts two legacy Streamlit import rules; this does not imply stricter style rules pass. `mypy src --ignore-missing-imports` passes on 28 source files.
- A Python wheel was built with the official snapshots included. Docker image build was not run because the local Docker daemon was unavailable.
- GitHub Actions passed on revision `71a93ad`; the run for `900282a` was still in progress at review time. Verify the exact candidate revision before a full PASS verdict.

UI design and final deployment are intentionally deferred for owner direction. This audit supports a source-search prototype handoff with the limitations above; it does not establish a validated legal-answer system or production readiness.

## Verification follow-up

On 2026-12-06, revision `0727bfe` passed GitHub Actions and the local suite: 64 tests passed with two dependency deprecation warnings. `ruff check .`, `mypy src --ignore-missing-imports`, and `python corpus/verify.py` passed. A wheel build with `python -m build --wheel --no-isolation` passed with a setuptools license-metadata deprecation warning. The Docker image build remains unverified because the local daemon was unavailable. This follow-up changes no verdict about legal answers, source completeness, or deployment.

## Source-answer follow-up

Reviewed revision: `b9a6f29`, 2026-12-06. The experimental source-answer endpoint now generates Groq answers over selected RBI NBFC or commercial-bank snapshots with citation-ID checks, selected attribution-pattern checks, and one bounded retry. This supersedes the earlier source-search-only scope; the legacy Streamlit UI is not connected to it.

- At the reviewed code revision the full local suite passed: 77 tests, with two dependency deprecation warnings. Ruff and mypy passed in focused verification. GitHub Actions later passed on revision `16238cc`, which includes the reviewed code; the run for `b9a6f29` was cancelled.
- Small contributor-authored live checks and a separate five-positive/five-negative set are documented in `eval/reports/source_answer_pilot.md` and `eval/reports/source_answer_check.md`. An attribution error was observed, and a targeted retry did not repeat it. These are not independent validation; citation and attribution checks do not verify all claims.
- A further five-case adversarial/unsupported probe is documented in `eval/reports/source_answer_adversarial.md`: four explicit refusals and one suppressed invalid-citation output. Its raw suppressed output was not retained. This does not establish prompt-injection resistance.
- The source corpus is limited to two dated RBI credit-facility snapshots; associated annexes and SEBI coverage are absent. A four-case commercial-bank retrieval pilot and one live answer smoke test are documented in `eval/reports/bank_retrieval_pilot.md`; they are not broad answer-quality evaluation. The existing deployed UI remains misleading. Docker build and final deployment are unverified.
- A subsequent bank-source answer pilot (`eval/reports/bank_answer_pilot.md`) found a citation-supported answer that confused bank lending restrictions with NBFC restrictions. Four other adversarial prompts returned insufficient evidence. The current checks did not catch the incorrect claim, so generated answers require human review.

Verdict: **INCOMPLETE for a portfolio-grade release**. The experimental answer path is available for frontend integration, but source breadth, independent answer-support and refusal evaluation, final interface, and deployment remain open. Do not present it as a verified legal-answer system.

## Pre-interface follow-up: 2026-12-06

Candidate code revision: `0c529e4`, with evaluation and documentation through `4513027`. The source catalog now exposes three selectable RBI and SEBI snapshots, and grouped search was exercised locally with the real embedding model: HTTP 200 and one result per source. The SEBI retrieval pilot found the labeled passage at top three in 2/4 dense, 4/4 hybrid and 3/4 reranked cases. These contributor-authored cases are too small to generalize.

The SEBI answer pilot found a misleading statement about the timing of a trading restriction despite a matching citation. The previously observed bank/NBFC obligation error also recurred after a targeted prompt change; an extra model-based support check labeled the original error supported. Both candidate mitigations were discarded. See `eval/reports/sebi_answer_pilot.md` and `eval/reports/answer_mitigation_check.md`.

The new experimental excerpt endpoint checks whether selected text appears in a retrieved passage, but does not verify relevance, completeness, or applicability. A four-case replay returned two matched selections and rejected two; an earlier attempt selected an incomplete fragment. See `eval/reports/source_excerpt_pilot.md`. The existing generated-answer endpoint remains experimental and must not be shown as verified legal guidance.

Full local verification at this candidate: 87 tests passed with two dependency deprecation warnings; Ruff and mypy passed; a wheel build succeeded with a setuptools metadata deprecation warning. Docker build remains unverified because the daemon was unavailable. GitHub Actions must be checked at the pushed candidate. An attempt to retrieve an official India Code snapshot did not complete; source-backed statutory coverage remains absent. The legacy UI still uses synthetic documents and misleading claims. The precise interface parity gaps are in `docs/feature-parity.md`.

Verdict: **INCOMPLETE**. Source-backed SEBI coverage and a safer excerpt option are available, but the observed generated-answer failures remain unresolved, independent claim-support evaluation is missing, and the UI and deployment are still outstanding. The excerpt option is not a substitute for a verified legal answer or professional review.

After the audit, revision `f49f0c4` allowed case-insensitive excerpt matching while returning the original source text. The 15 focused API and excerpt tests, Ruff, and mypy passed. Two previously inspected SEBI cases were replayed and returned matching text; this does not change the verdict or establish independent quality.

## Core workflow and interface follow-up

Candidate revision: `dd155d2`, 2026-12-06. The original demo pipeline now produces a response when reranking is disabled instead of treating RRF scores as reranker scores; provider selection is per request. A shared-index comparison against original pipeline revision `4801dff` found 0/10 versus 10/10 passage responses, with 9/10 target-document hits at three in both versions. These are ten existing contributor-authored demo cases, not a legal accuracy or refusal benchmark; without reranking unrelated queries can return passages. See `eval/reports/core_workflow_comparison.md`.

The new local web interface provides dated-source Q&A, the original demo regulator choices and providers, examples, top-k, reranking, source passages, a source catalog and an evaluation explanation. Browser checks exercised a statutory demo question, catalog navigation, an official SEBI question, and a 390px viewport with no horizontal overflow. A live demo-provider request returned HTTP 200 but did not match the strict citation validator, and the interface showed a review state. The citation-spacing issue found in the SEBI test was separately covered by tests. Citation matches do not validate factual support.

Full local suite at the interface candidate: 93 tests passed with two dependency warnings. Subsequent prompt changes passed 12 focused tests; Ruff and mypy passed, as did the wheel build with a setuptools metadata warning. The Docker daemon is unavailable, so the container build remains unverified. The container launch configuration was changed to serve the new UI but has not been deployed. A public release also requires provider cost and abuse controls, deployment verification, and review of the known answer errors. The UI retains a clearly labeled synthetic demo corpus rather than representing it as official law.

Verdict: **local prototype improved; public release incomplete**. The measured no-reranking improvement is limited to passage availability on the specified demo cases. The system remains a research aid and requires source review.

## Theme follow-up

The interface now provides a light/dark switch with a browser-saved selection and a system preference default. In a local browser, switching both ways, persistence across reloads, system preference changes, and a 390px viewport were checked. The web-interface tests, JavaScript syntax check, Ruff, and wheel build passed; the wheel includes the theme stylesheet. This visual check does not alter the release verdict above.

## Audit workspace review

Used original revision `4801dff` as the feature baseline and reused the tested FastAPI retrieval and provider paths. The workspace restores persistent controls, dedicated corpus, evaluation and architecture views, a filterable demo document table, and side-by-side response and evidence panes. The corpus tables label the official snapshots and generated collection separately. Timing displays only stages supplied by the active endpoint.

The full local suite passed with 94 tests and two dependency warnings. Ruff, mypy, JavaScript syntax checking and the wheel build passed. A local Chrome check covered both corpus tables, demo filtering, navigation, top-K on a statutory demo query, offline SEBI search, and one live Groq SEBI answer with page links. The mobile view at 390 pixels had no horizontal overflow in dark mode. The final presentation adjustment aligns evidence IDs with the answer and renders basic emphasis as text nodes.

Verdict: local workspace ready for owner review. Gemini generation and public hosting were outside this check. The live answer check does not change the answer-quality findings above.

## Shared-source retrieval follow-up

Five official RBI and SEBI documents were added, bringing the selectable official corpus to eight. The shared in-memory index supports cross-document search and answers with source/page metadata. Three precommitted contributor-authored comparison questions produced both labeled pages in 2/3 cases at top ten. A single-source baseline necessarily found at most one of each pair. The third shared search found the intended regulations document on another page but missed its labeled page.

A live Groq comparison returned the expected bank and NBFC page citations and a supported one-day minimum. The first local request took 109.19 seconds, including cold index construction. This single smoke test does not resolve the earlier answer-quality limitations. Hash checks, 95 tests, Ruff, mypy and JavaScript syntax checking passed. The added index is in memory and rebuilds on restart. See `eval/reports/multi_source_retrieval.md` for the method and limits.

## Embedding cache follow-up

The official index now reuses per-document vectors keyed to source text and pinned model revision. The in-memory search structures still rebuild after restart. On this local CPU, a fresh-process live request with prepared cache took 14.70 seconds, compared with the earlier 109.19-second uncached request. These were single observations at different times. The three-case retrieval check produced the same labeled-page hits. Cache tests cover reuse across combined and single-source indexes, text and model changes, and corrupt files. The full local suite passed 98 tests with two dependency warnings; Ruff, mypy and the wheel build passed. The image configuration prebuilds the vectors, but the Docker daemon was unavailable so the image build and deployment remain unverified.

## Vercel deployment

Vercel built the CPU container and assigned the public alias `https://indiccompliance.vercel.app/`. The first build failed opening the demo SQLite database. The retry passed after moving the demo index paths into writable scratch space and excluding local index artifacts. The image build prepared the official embedding cache.

Unauthenticated requests returned HTTP 200 for the homepage, JavaScript asset, eight-source catalog, and official passage search. The first hosted cross-document search took 11.89 seconds and returned both expected RBI pages. The initial deployment served source passages and returned HTTP 503 for AI answers until the Groq credential was configured.

After owner approval, the Groq credential was stored as a sensitive Vercel production secret. Deployment `dpl_BpHC7s37hXkgXeRwLz6VSh1ztprs` returned a public, unauthenticated answer in 14.48 seconds with HTTP 200 and citations to commercial-bank page 22 and NBFC page 18. This smoke test verifies the hosted answer path on one question.
