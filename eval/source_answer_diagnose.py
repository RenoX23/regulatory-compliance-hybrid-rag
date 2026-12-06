"""Capture raw model output for previously rejected fixed evaluation cases."""

import json
from pathlib import Path

from fastapi.testclient import TestClient

from src.api import app
from src.generation.source_answer import groq_source_generator
from src.generation.source_prompt import SOURCE_SYSTEM_PROMPT, build_source_prompt


def main() -> None:
    """Rerun rejected fixed cases and save their raw output for local review."""
    root = Path(__file__).resolve().parent
    prior = json.loads((root / "local-answer-run.json").read_text(encoding="utf-8"))
    output = root / "local-answer-run-diagnostics.json"
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite {output}")
    results = []
    with TestClient(app) as client:
        for row in prior["rows"]:
            if row["response"].get("status") != "invalid_citations":
                continue
            response = client.post("/experimental/source-search", json={"query": row["query"], "rerank": True})
            response.raise_for_status()
            passages = response.json()["results"]
            answer = groq_source_generator(SOURCE_SYSTEM_PROMPT, build_source_prompt(row["query"], passages))
            results.append({"id": row["id"], "raw_answer": answer})
    with output.open("x", encoding="utf-8") as stream:
        json.dump(results, stream, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
