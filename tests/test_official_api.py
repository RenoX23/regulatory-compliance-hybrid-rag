"""Exercise experimental source search without loading models."""

from fastapi.testclient import TestClient

from src import api


def test_source_catalog_lists_only_selectable_snapshots():
    response = TestClient(api.app).get("/experimental/sources")
    assert response.status_code == 200
    sources = response.json()["sources"]
    assert {source["id"] for source in sources} == set(api.get_args(api.SourceId))
    assert all(source["source_url"].startswith("https://") and source["status_note"] for source in sources)
    assert all("filename" not in source for source in sources)


def test_source_search_exposes_provenance_without_claiming_legal_answer(monkeypatch):
    class FakeIndex:
        def search(self, query, top_k):
            return [{"source_id": "sample", "page_number": 4, "source_url": "https://example.org/doc.pdf",
                     "version_status": "dated-snapshot", "text": "A source passage"}]

    monkeypatch.setattr(api, "get_official_index", lambda source_id: FakeIndex())
    response = TestClient(api.app).post("/experimental/source-search", json={"query": "sample query"})
    assert response.status_code == 200
    body = response.json()
    assert "verify applicability" in body["notice"]
    assert body["evidence_sufficiency"] == "not_assessed"
    assert body["retrieval_method"] == "hybrid"
    assert body["results"][0]["page_number"] == 4
    assert body["results"][0]["source_url"] == "https://example.org/doc.pdf"
    assert body["results"][0]["source_page_url"] == "https://example.org/doc.pdf#page=4"
    assert "answer" not in body


def test_source_search_optional_reranking(monkeypatch):
    class FakeIndex:
        def search(self, query, top_k, candidate_k):
            assert top_k == 20 and candidate_k == 20
            return [{"text": "first", "page_number": 1, "source_url": "https://example.org/doc.pdf"},
                    {"text": "second", "page_number": 2, "source_url": "https://example.org/doc.pdf"}]

    class FakeModel:
        def predict(self, pairs, show_progress_bar):
            return [0.1, 0.9]

    monkeypatch.setattr(api, "get_official_index", lambda source_id: FakeIndex())
    monkeypatch.setattr(api, "get_official_reranker", lambda: FakeModel())
    response = TestClient(api.app).post(
        "/experimental/source-search", json={"query": "valid query", "top_k": 1, "rerank": True}
    )
    assert response.status_code == 200
    assert response.json()["retrieval_method"] == "hybrid_reranked"
    assert response.json()["results"][0]["page_number"] == 2


def test_source_search_passes_explicit_source_and_rejects_unknown(monkeypatch):
    selected = []
    class FakeIndex:
        def search(self, query, top_k):
            return []
    def get_index(source_id):
        selected.append(source_id)
        return FakeIndex()
    monkeypatch.setattr(api, "get_official_index", get_index)
    client = TestClient(api.app)
    response = client.post("/experimental/source-search", json={"query": "valid query", "source_id": "rbi-commercial-bank-credit-2026"})
    assert response.status_code == 200
    assert selected == ["rbi-commercial-bank-credit-2026"]
    response = client.post("/experimental/source-search", json={"query": "valid query", "source_id": "sebi-surveillance-2026"})
    assert response.status_code == 200
    assert selected[-1] == "sebi-surveillance-2026"
    assert client.post("/experimental/source-search", json={"query": "valid query", "source_id": "unknown"}).status_code == 422


def test_shared_corpus_search_and_answer_keep_citations_from_both_sources(monkeypatch):
    from src.generation import source_answer

    class FakeIndex:
        def search(self, query, top_k):
            return [
                {"text": "Bank passage", "title": "Bank document", "source_id": "bank",
                 "page_number": 4, "source_url": "https://example.org/bank.pdf", "version_status": "dated"},
                {"text": "NBFC passage", "title": "NBFC document", "source_id": "nbfc",
                 "page_number": 7, "source_url": "https://example.org/nbfc.pdf", "version_status": "dated"},
            ]

    def get_index(source_id):
        assert source_id == "all"
        return FakeIndex()

    monkeypatch.setattr(api, "get_official_index", get_index)
    monkeypatch.setattr(api.settings, "GROQ_API_KEY", "test-key")
    monkeypatch.setattr(source_answer, "groq_source_generator", lambda *_: "Bank rule [S1] and NBFC rule [S2].")
    client = TestClient(api.app)
    response = client.post("/experimental/source-answer", json={"query": "Compare the rules", "source_id": "all"})
    assert response.status_code == 200
    body = response.json()
    assert [(item["title"], item["page"]) for item in body["citations"]] == [("Bank document", 4), ("NBFC document", 7)]
    assert body["retrieved_passages"][1]["source_page_url"].endswith("#page=7")


def test_search_all_keeps_results_grouped_by_source(monkeypatch):
    calls = []

    def search(request):
        calls.append(request.source_id)
        assert request.top_k == 2
        return {"source_id": request.source_id, "results": []}

    monkeypatch.setattr(api, "search_official_sources", search)
    response = TestClient(api.app).post("/experimental/source-search-all", json={"query": "valid query", "top_k": 2})
    assert response.status_code == 200
    assert calls == list(api.get_args(api.SourceId))
    assert [group["source_id"] for group in response.json()["groups"]] == calls


def test_source_search_fails_without_leaking_internal_error(monkeypatch):
    def fail(source_id):
        raise RuntimeError("internal secret path")

    monkeypatch.setattr(api, "get_official_index", fail)
    client = TestClient(api.app)
    assert client.post("/experimental/source-search", json={"query": "   "}).status_code == 400
    response = client.post("/experimental/source-search", json={"query": "valid query"})
    assert response.status_code == 503
    assert "internal secret path" not in response.text


def test_legacy_query_and_health_do_not_expose_internal_errors(monkeypatch):
    def fail():
        raise RuntimeError("internal secret path")

    monkeypatch.setattr(api, "get_pipeline", fail)
    client = TestClient(api.app)
    for response in [client.get("/health"), client.post("/query", json={"query": "valid query"})]:
        assert response.status_code in (500, 503)
        assert "internal secret path" not in response.text


def test_health_rejects_empty_indexes(monkeypatch):
    from unittest.mock import Mock

    pipeline = Mock()
    pipeline.indexer.dense_index.count.return_value = 0
    pipeline.indexer.sparse_index.count.return_value = 4
    monkeypatch.setattr(api, "get_pipeline", lambda: pipeline)
    response = TestClient(api.app).get("/health")
    assert response.status_code == 503
    assert response.json()["detail"] == "Search indexes are not ready."


def test_source_answer_requires_provider_and_maps_citation(monkeypatch):
    from src.generation import source_answer

    client = TestClient(api.app)
    monkeypatch.setattr(api.settings, "GROQ_API_KEY", None)
    assert client.post("/experimental/source-answer", json={"query": "valid query"}).status_code == 503
    monkeypatch.setattr(api.settings, "GROQ_API_KEY", "test-key")
    source = {"text": "source text", "page_number": 4, "source_url": "https://example.org/doc.pdf", "version_status": "dated"}
    monkeypatch.setattr(api, "search_official_sources", lambda request: {"results": [source]})
    monkeypatch.setattr(source_answer, "groq_source_generator", lambda system, prompt: "A finding [S1]")
    response = client.post("/experimental/source-answer", json={"query": "valid query"})
    assert response.status_code == 200
    assert response.json()["citations"][0]["page"] == 4
    assert response.json()["support_verified"] is False
    latency = response.json()["latency_ms"]
    assert set(latency) == {"retrieval", "generation", "total"}
    assert all(value >= 0 for value in latency.values())


def test_source_excerpts_return_only_matching_text(monkeypatch):
    import json
    from src.generation import source_answer

    source = {"text": "The bank shall formulate a loan policy with board approval within prudential guidelines.",
              "page_number": 4, "source_url": "https://example.org/doc.pdf", "version_status": "dated"}
    monkeypatch.setattr(api.settings, "GROQ_API_KEY", "test-key")
    monkeypatch.setattr(api, "search_official_sources", lambda request: {"results": [source]})
    output = json.dumps({"selections": [{"id": "S1", "quote": source["text"]}]})
    monkeypatch.setattr(source_answer, "groq_source_generator", lambda system, prompt: output)
    response = TestClient(api.app).post("/experimental/source-excerpts", json={"query": "valid query"})
    assert response.status_code == 200
    assert response.json()["excerpts"][0]["text"] == source["text"]
    assert "incomplete or irrelevant" in response.json()["notice"]
