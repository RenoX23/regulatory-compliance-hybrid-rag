# IndicCompliance

**Ask a question about an RBI or SEBI document and inspect the exact pages behind the answer.**

Regulatory research often means opening multiple PDFs, finding the relevant provision, and checking which document applies. IndicCompliance brings that workflow into one browser workspace. Search by concept or provision reference, compare passages across documents, and open the publisher’s PDF at the cited page.

**[Try the live demo](https://indiccompliance.vercel.app/)** · [Source manifest](corpus/manifest.json) · [Evaluation reports](eval/reports/) · [Delivery audit](AUDIT.md)

![IndicCompliance production workspace with the question form and research findings panel](screenshots/indiccompliance-live.png)

## Try it

With **All official documents** and **Groq · AI answer** selected, ask:

> Compare the minimum digital loan cooling-off period for NBFCs and commercial banks.

The production smoke test returned an answer with citations to page **18** of the RBI NBFC directions and page **22** of the commercial-bank directions. Expand **Retrieved passages** to inspect the evidence or open the original pages. Choose **Offline · source passages** to run retrieval without calling the answer model.

The official collection contains **8 RBI and SEBI documents across 456 PDF pages**, focused on credit, digital lending, market surveillance, and insider trading. The app can search them together or individually. The legacy demonstration collection is separately labeled and contains project-generated material.

## How it works

```mermaid
flowchart LR
    A["Official PDFs"] --> B["Verify hashes and chunk by page"]
    B --> C["Dense search · BGE and ChromaDB"]
    B --> D["Keyword search · BM25"]
    C --> E["Reciprocal rank fusion"]
    D --> E
    E --> F["Optional cross-encoder reranking"]
    F --> G["Passages or Groq answer"]
    G --> H["Page links and evidence"]
```

The parser builds chunks of up to **250 words** with **30 words of overlap**, keeping each chunk on one PDF page. Every result retains its source, page, and version metadata. Dense and keyword retrieval are fused by rank to handle both paraphrased questions and exact references. The cross-encoder is optional because its benefit varies by source. The generation path checks citation identifiers against retrieved passages before displaying the response.

The FastAPI app and browser interface run together in a **CPU-only Vercel container**. The image build prepares document embeddings. At runtime, the app reuses those vectors when the text and pinned model revision match. The production key is stored as a Vercel secret.

## Evaluation

The retrieval pilots measure whether the labeled passage appeared in the first three results on each small, contributor-authored set.

| Official source | Dense | Hybrid | Hybrid + reranking |
| --- | ---: | ---: | ---: |
| RBI NBFC credit facilities | 8/10 | 9/10 | 10/10 |
| RBI commercial-bank credit facilities | 4/4 | 4/4 | 3/4 |
| SEBI market surveillance | 2/4 | 4/4 | 3/4 |

- **Cross-document retrieval.** In three comparison questions with two labeled pages each, the shared index retrieved **5/6 labeled pages** at top 10 and both pages in **2/3 questions**. The single-document baseline retrieved **3/6** and could only access one of the expected documents. [Method and cases](eval/reports/multi_source_retrieval.md)
- **Startup.** A fresh local answer request took **109.19 s** before the embedding cache and **14.70 s** with the prepared cache. One unauthenticated production answer request took **14.48 s**. These are individual measurements from different runs. [Verification](AUDIT.md)
- **Answer quality.** The [bank](eval/reports/bank_answer_pilot.md) and [SEBI](eval/reports/sebi_answer_pilot.md) pilots found instances where a cited answer misinterpreted a passage. The reported retrieval scores measure evidence lookup. General answer accuracy and legal applicability remain unverified.

## Run locally

Use **Python 3.11**. Create a virtual environment, activate it, then run:

```bash
python -m venv .venv
# Activate .venv using the command for your shell.
python -m pip install -r requirements.txt
python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
```

Open [localhost:8000](http://127.0.0.1:8000/) for the workspace or [localhost:8000/docs](http://127.0.0.1:8000/docs) for the API. The first retrieval may download local models and build the index. For generated answers, set `GROQ_API_KEY` in your environment or a local `.env` file. Passage search works without a Groq key.

```bash
python corpus/verify.py
python -m eval.multi_source_retrieval
python -m pytest tests -q
```

| Path | Purpose |
| --- | --- |
| [corpus/](corpus/) | Official documents, publisher links, version notes, and hashes |
| [src/](src/) | FastAPI, ingestion, indexing, retrieval, answer generation, and browser UI |
| [eval/](eval/) | Fixed evaluation cases, reproducible runners, and reports |
| [tests/](tests/) | Unit and integration tests |
| [Dockerfile.vercel](Dockerfile.vercel) | Production container with prebuilt document embeddings |
