"""Exercise experimental source search without loading models."""

from fastapi.testclient import TestClient

from src import api


def test_source_search_exposes_provenance_without_claiming_legal_answer(monkeypatch):
    class FakeIndex:
        def search(self, query, top_k):
            return [{"source_id": "sample", "page_number": 4, "source_url": "https://example.org/doc.pdf",
                     "version_status": "dated-snapshot", "text": "A source passage"}]

    monkeypatch.setattr(api, "get_official_index", lambda: FakeIndex())
    response = TestClient(api.app).post("/experimental/source-search", json={"query": "sample query"})
    assert response.status_code == 200
    body = response.json()
    assert "verify applicability" in body["notice"]
    assert body["evidence_sufficiency"] == "not_assessed"
    assert body["results"][0]["page_number"] == 4
    assert body["results"][0]["source_url"] == "https://example.org/doc.pdf"
    assert "answer" not in body


def test_source_search_fails_without_leaking_internal_error(monkeypatch):
    def fail():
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
