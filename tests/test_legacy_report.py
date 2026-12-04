"""Check that legacy heuristics cannot be reported as acceptance gates."""

from eval.run_evaluation import generate_markdown_report


def test_legacy_report_labels_heuristics_and_avoids_pass_claim(tmp_path):
    baseline = {"context_precision_mrr": 0.9, "hit_rate_at_3": 0.9}
    reranked = {**baseline, "faithfulness": 0.96, "citation_precision": 0.9,
                "refusal_accuracy": 1.0, "mean_latency_ms": 100.0}
    summary = {"total_queries_evaluated": 2, "dense_baseline": baseline,
               "hybrid_rrf_no_rerank": baseline, "hybrid_rrf_plus_reranker": reranked,
               "improvements": {"context_precision_lift_percent": 7.8}}
    report = generate_markdown_report(summary, tmp_path / "report.md").read_text(encoding="utf-8")
    assert "generated-corpus relevance labels" in report
    assert "not establish claim entailment" in report
    assert "PASSED" not in report
