"""FastAPI service for the regulatory retrieval prototype."""

import json
import logging
import time
from threading import Lock
from typing import Any, Dict, Literal, Optional, get_args

from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.config import settings
from src.generation.pipeline import RegulatoryRAGPipeline
from src.schemas import QueryRequest, QueryResponse, Regulator

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Regulatory Compliance Hybrid RAG API",
    description=(
        "Experimental regulatory retrieval. The legacy query endpoint uses generated text; "
        "the separate source-search endpoint uses a dated RBI NBFC snapshot."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Enable CORS for cross-domain UI or client integrations
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pipeline Singleton
_pipeline: Optional[RegulatoryRAGPipeline] = None
_official_indexes: dict[str, Any] = {}
_official_embeddings = None
_official_index_lock = Lock()
_official_reranker = None
_official_reranker_lock = Lock()


SourceId = Literal[
    "rbi-nbfc-credit-2026", "rbi-commercial-bank-credit-2026", "sebi-surveillance-2026",
    "sebi-pit-regulations-2025", "sebi-pit-faq-2026", "rbi-nbfc-faq-2026",
    "rbi-floating-loan-faq-2025", "rbi-financial-awareness-2024",
]


class SourceSearchOptions(BaseModel):
    """Shared controls for experimental source search."""

    query: str = Field(min_length=3, max_length=1000)
    top_k: int = Field(default=3, ge=1, le=10)
    rerank: bool = False


class SourceSearchRequest(SourceSearchOptions):
    """Search one explicitly selected snapshot."""

    source_id: SourceId | Literal["all"] = "rbi-nbfc-credit-2026"


@app.get("/experimental/sources", tags=["Experimental"])
def list_official_sources() -> Dict[str, Any]:
    """List selectable source snapshots and their provenance."""
    try:
        manifest = json.loads((settings.BASE_DIR / "corpus" / "manifest.json").read_text(encoding="utf-8"))
        allowed = set(get_args(SourceId))
        fields = ("id", "title", "issuer", "source_url", "document_updated", "pages", "status", "status_note")
        sources = [{field: entry[field] for field in fields if field in entry}
                   for entry in manifest if entry.get("id") in allowed]
        if {source["id"] for source in sources} != allowed or len(sources) != len(allowed):
            raise ValueError("Source manifest does not match selectable sources")
    except (OSError, ValueError, TypeError, KeyError):
        logger.exception("Source manifest unavailable or invalid")
        raise HTTPException(status_code=503, detail="Source catalog is temporarily unavailable.") from None
    return {"sources": sources}


@app.get("/corpus/demo", tags=["Indexing"])
def list_demo_documents() -> dict[str, list[dict[str, str]]]:
    """List metadata for the generated demonstration collection."""
    from src.ingestion.corpus_data import REGULATORY_DOCUMENTS

    fields = ("doc_id", "regulator", "title", "circular_number", "issue_date", "subject")
    return {"documents": [{field: document[field] for field in fields} for document in REGULATORY_DOCUMENTS]}


def get_official_index(source_id: str = "rbi-nbfc-credit-2026"):
    """Lazily build an isolated index for each explicitly selected source."""
    global _official_embeddings
    if source_id not in _official_indexes:
        with _official_index_lock:
            if source_id not in _official_indexes:
                from src.indexing.embeddings import (
                    OFFICIAL_EMBEDDING_MODEL,
                    OFFICIAL_EMBEDDING_REVISION,
                    SentenceTransformerEmbeddings,
                )
                from src.indexing.official_index import OfficialSnapshotIndex
                from src.ingestion.official_snapshots import chunk_source_pages, extract_snapshot

                source_ids = get_args(SourceId) if source_id == "all" else (source_id,)
                pages = []
                for selected_source in source_ids:
                    pages.extend(extract_snapshot(settings.BASE_DIR / "corpus", selected_source))
                if _official_embeddings is None:
                    _official_embeddings = SentenceTransformerEmbeddings(
                        model_name=OFFICIAL_EMBEDDING_MODEL, device="cpu", revision=OFFICIAL_EMBEDDING_REVISION
                    )
                _official_indexes[source_id] = OfficialSnapshotIndex(
                    chunk_source_pages(pages), _official_embeddings,
                    cache_dir=settings.DATA_DIR / "official-cache",
                    model_key=f"{OFFICIAL_EMBEDDING_MODEL}@{OFFICIAL_EMBEDDING_REVISION}",
                )
    return _official_indexes[source_id]


def get_official_reranker():
    """Load the pinned cross-encoder only when explicitly requested."""
    global _official_reranker
    if _official_reranker is None:
        with _official_reranker_lock:
            if _official_reranker is None:
                from sentence_transformers import CrossEncoder
                from src.retrieval.official_reranker import RERANKER_MODEL, RERANKER_REVISION

                _official_reranker = CrossEncoder(RERANKER_MODEL, device="cpu", revision=RERANKER_REVISION)
    return _official_reranker


@app.post("/experimental/source-search", tags=["Experimental"])
def search_official_sources(request: SourceSearchRequest) -> Dict[str, Any]:
    """Return source passages, not a legal answer or a claim of current applicability."""
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")
    try:
        if request.rerank:
            from src.retrieval.official_reranker import rerank_passages

            candidates = get_official_index(request.source_id).search(request.query, top_k=20, candidate_k=20)
            results = rerank_passages(request.query, candidates, get_official_reranker(), request.top_k)
        else:
            results = get_official_index(request.source_id).search(request.query, top_k=request.top_k)
        results = [
            {**result, "source_page_url": f"{result['source_url']}#page={result['page_number']}"}
            for result in results
        ]
    except Exception:
        logger.exception("Experimental source search failed")
        raise HTTPException(status_code=503, detail="Source search is temporarily unavailable.") from None
    return {
        "notice": "Experimental passage retrieval from dated sources; verify applicability and amendments.",
        "source_id": request.source_id,
        "evidence_sufficiency": "not_assessed",
        "retrieval_method": "hybrid_reranked" if request.rerank else "hybrid",
        "results": results,
    }


@app.post("/experimental/source-search-all", tags=["Experimental"])
def search_all_official_sources(request: SourceSearchOptions) -> Dict[str, Any]:
    """Search each snapshot separately without comparing uncalibrated scores."""
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")
    groups = []
    for source_id in get_args(SourceId):
        source_request = SourceSearchRequest(**request.model_dump(), source_id=source_id)
        groups.append(search_official_sources(source_request))
    return {"notice": "Results are grouped by dated source; they are not ranked across sources.",
            "groups": groups}


@app.post("/experimental/source-answer", tags=["Experimental"])
def answer_from_official_sources(request: SourceSearchRequest) -> Dict[str, Any]:
    """Generate a source-referenced answer; citation matches do not verify claims."""
    from src.generation.source_answer import generate_source_answer, groq_source_generator

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")
    if not settings.GROQ_API_KEY:
        raise HTTPException(status_code=503, detail="Source answer provider is not configured.")
    started = time.perf_counter()
    search_result = search_official_sources(request)
    retrieved = time.perf_counter()
    try:
        response = generate_source_answer(request.query, search_result["results"], groq_source_generator)
    except Exception:
        logger.exception("Source answer generation failed")
        raise HTTPException(status_code=503, detail="Source answer generation is temporarily unavailable.") from None
    finished = time.perf_counter()
    return {**response, "retrieved_passages": search_result["results"],
            "latency_ms": {"retrieval": round((retrieved - started) * 1000, 2),
                           "generation": round((finished - retrieved) * 1000, 2),
                           "total": round((finished - started) * 1000, 2)},
            "notice": "Experimental answer from dated sources; citation matches do not verify claims."}


@app.post("/experimental/source-excerpts", tags=["Experimental"])
def select_official_source_excerpts(request: SourceSearchRequest) -> Dict[str, Any]:
    """Return model-selected text only after matching it to retrieved passages."""
    from src.generation.source_answer import groq_source_generator
    from src.generation.source_extract import select_source_excerpts

    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query string cannot be empty.")
    if not settings.GROQ_API_KEY:
        raise HTTPException(status_code=503, detail="Source answer provider is not configured.")
    started = time.perf_counter()
    search_result = search_official_sources(request)
    retrieved = time.perf_counter()
    try:
        response = select_source_excerpts(request.query, search_result["results"], groq_source_generator)
    except Exception:
        logger.exception("Source excerpt selection failed")
        raise HTTPException(status_code=503, detail="Source excerpt selection is temporarily unavailable.") from None
    finished = time.perf_counter()
    return {**response, "retrieved_passages": search_result["results"],
            "latency_ms": {"retrieval": round((retrieved - started) * 1000, 2),
                           "selection": round((finished - retrieved) * 1000, 2),
                           "total": round((finished - started) * 1000, 2)},
            "notice": "Matched text can be incomplete or irrelevant; review the source and applicability."}


def get_pipeline() -> RegulatoryRAGPipeline:
    """Retrieve or initialize the singleton RAG pipeline."""
    global _pipeline
    if _pipeline is None:
        _pipeline = RegulatoryRAGPipeline()
    return _pipeline


@app.get("/health", tags=["System"])
def health_check() -> Dict[str, Any]:
    """Health check endpoint confirming index readiness and component availability."""
    try:
        pipeline = get_pipeline()
        dense_count = pipeline.indexer.dense_index.count()
        sparse_count = pipeline.indexer.sparse_index.count()
        if dense_count == 0 or sparse_count == 0:
            raise HTTPException(status_code=503, detail="Search indexes are not ready.")
        return {
            "status": "healthy",
            "service": "regulatory-compliance-hybrid-rag",
            "version": "1.0.0",
            "timestamp": time.time(),
            "indices": {
                "dense_chunks_indexed": dense_count,
                "sparse_chunks_indexed": sparse_count,
                "ready": dense_count > 0 and sparse_count > 0,
            },
        }
    except HTTPException:
        raise
    except Exception:
        logger.exception("Health check failed")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service initialization failed.",
        ) from None


@app.get("/index/status", tags=["Indexing"])
def index_status() -> Dict[str, Any]:
    """Get metadata on the indexed regulatory corpus and configured ML models."""
    pipeline = get_pipeline()
    return {
        "status": "ready",
        "dense_count": pipeline.indexer.dense_index.count(),
        "sparse_count": pipeline.indexer.sparse_index.count(),
        "embedding_model": settings.EMBEDDING_MODEL_NAME,
        "reranker_model": settings.RERANKER_MODEL_NAME,
        "dense_top_k": settings.RETRIEVAL_DENSE_TOP_K,
        "sparse_top_k": settings.RETRIEVAL_SPARSE_TOP_K,
        "rrf_k": settings.RRF_K,
        "min_confidence_threshold": settings.MIN_CONFIDENCE_THRESHOLD,
        "supported_regulators": [r.value for r in Regulator],
    }


@app.post("/query", response_model=QueryResponse, tags=["RAG"])
def query_regulatory_corpus(request: QueryRequest) -> QueryResponse:
    """Execute end-to-end regulatory compliance retrieval, reranking, and generation.

    Accepts a user query, applies hybrid search (dense ChromaDB + sparse BM25),
    fuses candidate lists via Reciprocal Rank Fusion (RRF), computes cross-encoder
    reranking scores and checks citation metadata. It does not verify legal claims.
    """
    if not request.query.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query string cannot be empty.",
        )
    if request.provider == "groq" and not settings.GROQ_API_KEY:
        raise HTTPException(status_code=503, detail="Groq is not configured on this server.")
    if request.provider == "gemini" and not settings.GEMINI_API_KEY:
        raise HTTPException(status_code=503, detail="Gemini is not configured on this server.")

    try:
        pipeline = get_pipeline()
        response = pipeline.query(request)
        return response
    except Exception:
        logger.exception("Regulatory query failed")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Retrieval or generation failed.",
        ) from None


@app.get("/benchmark/summary", tags=["Evaluation"])
def get_benchmark_summary() -> Dict[str, Any]:
    """Retrieve quantitative Ragas-aligned evaluation metrics and benchmark summaries."""
    report_path = settings.BASE_DIR / "eval" / "reports" / "benchmark_summary.json"
    if not report_path.exists():
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Benchmark report has not been generated yet.",
        )
    with open(report_path, "r", encoding="utf-8") as f:
        return json.load(f)


_web_dir = settings.BASE_DIR / "src" / "web"
if _web_dir.is_dir():
    app.mount("/assets", StaticFiles(directory=_web_dir), name="assets")

    @app.get("/", include_in_schema=False)
    def research_interface() -> FileResponse:
        """Serve the local research interface."""
        return FileResponse(_web_dir / "index.html")
