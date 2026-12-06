"""Compare the original and current no-reranking demo workflow on fixed cases."""

import json
import subprocess
from pathlib import Path

from eval.benchmark_data import BENCHMARK_QA_PAIRS
from src.generation.llm import DeterministicComplianceGenerator
from src.generation.pipeline import RegulatoryRAGPipeline
from src.schemas import QueryRequest


def main() -> None:
    """Use the same current index and deterministic generator for both pipeline versions."""
    root = Path(__file__).resolve().parent.parent
    source = subprocess.check_output(
        ["git", "-c", f"safe.directory={root.as_posix()}", "show", "4801dff:src/generation/pipeline.py"],
        cwd=root, text=True, encoding="utf-8",
    )
    namespace: dict = {}
    exec(compile(source, "original_pipeline.py", "exec"), namespace)
    current = RegulatoryRAGPipeline(generator=DeterministicComplianceGenerator())
    original = namespace["RegulatoryRAGPipeline"](
        indexer=current.indexer, reranker=current.reranker, generator=current.generator, validator=current.validator,
    )
    result = {"cases": 0, "baseline_passage_responses": 0, "current_passage_responses": 0,
              "baseline_document_hits_at_3": 0, "current_document_hits_at_3": 0}
    for case in BENCHMARK_QA_PAIRS[:10]:
        request = QueryRequest(query=case["query"], top_k=3, enable_reranking=False)
        for label, pipeline in (("baseline", original), ("current", current)):
            response = pipeline.query(request)
            result[f"{label}_passage_responses"] += int(not response.answer.startswith("INSUFFICIENT_REGULATORY_EVIDENCE"))
            result[f"{label}_document_hits_at_3"] += int(any(
                chunk.metadata.doc_id == case["target_doc_id"] for chunk in response.retrieved_chunks
            ))
        result["cases"] += 1
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
