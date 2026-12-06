"""Ensure live evaluation keeps completed rows when a request fails."""

import json
import sys
from types import SimpleNamespace

import pytest

from eval import source_answer_run


def test_partial_run_is_saved_on_provider_failure(monkeypatch, tmp_path):
    class Client:
        def __init__(self, app):
            self.calls = 0

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def post(self, *args, **kwargs):
            self.calls += 1
            return SimpleNamespace(status_code=200 if self.calls == 1 else 503,
                                   json=lambda: {"status": "insufficient_evidence"})

    output = tmp_path / "run.json"
    monkeypatch.setattr(source_answer_run, "TestClient", Client)
    monkeypatch.setattr(source_answer_run.settings, "GROQ_API_KEY", "fake-key")
    monkeypatch.setattr(sys, "argv", ["run", "--output", str(output)])
    with pytest.raises(RuntimeError, match="HTTP 503"):
        source_answer_run.main()
    result = json.loads(output.read_text(encoding="utf-8"))
    assert len(result["rows"]) == 1
    assert result["run_status"] == "failed"
    assert result["failure"]["http_status"] == 503
