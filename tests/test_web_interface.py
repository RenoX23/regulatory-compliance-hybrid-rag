"""Smoke-test the packaged research interface and assets."""

from fastapi.testclient import TestClient

from src.api import app, settings


def test_research_interface_and_assets_are_served():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert 'id="research-title"' in response.text
    for view in ("research", "sources", "evaluation", "architecture"):
        assert f'data-view="{view}"' in response.text
    assert 'id="query-form"' in response.text
    assert 'id="theme-toggle"' in response.text
    assert 'aria-pressed="false"' in response.text
    assert client.get("/assets/style.css").status_code == 200
    assert client.get("/assets/theme.css").status_code == 200
    assert client.get("/assets/app.js").status_code == 200


def test_demo_catalog_serves_metadata_for_each_regulator():
    response = TestClient(app).get("/corpus/demo")
    assert response.status_code == 200
    documents = response.json()["documents"]
    assert {document["regulator"] for document in documents} == {"RBI", "SEBI", "STATUTORY"}
    assert all(document["title"] and "sections" not in document for document in documents)


def test_unconfigured_selected_provider_has_clear_error(monkeypatch):
    monkeypatch.setattr(settings, "GEMINI_API_KEY", None)
    response = TestClient(app).post("/query", json={"query": "sample question", "provider": "gemini"})
    assert response.status_code == 503
    assert response.json()["detail"] == "Gemini is not configured on this server."
