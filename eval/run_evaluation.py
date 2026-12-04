"""CLI runner to execute quantitative evaluation and generate compliance benchmark reports."""

import argparse
import json
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from eval.evaluator import RegulatoryRAGEvaluator
from eval.benchmark_data import ALL_BENCHMARK_QA

console = Console()


def generate_markdown_report(summary: dict, report_path: Path) -> Path:
    """Render comprehensive Markdown benchmark report."""
    report_path.parent.mkdir(parents=True, exist_ok=True)

    dense = summary["dense_baseline"]
    hybrid = summary["hybrid_rrf_no_rerank"]
    rerank = summary["hybrid_rrf_plus_reranker"]
    total_q = summary["total_queries_evaluated"]

    content = f"""# Legacy heuristic evaluation report

This report evaluates the generated demonstration corpus. Its metrics are
heuristics, not verified legal accuracy, Ragas faithfulness, or acceptance gates.
The word-overlap score does not establish claim entailment; the reciprocal-rank
implementation awards partial credit and is not standard MRR. Refusal accuracy
includes positive cases automatically scored as correct.

- Queries evaluated: {total_q}
- Dense legacy rank score: {dense['context_precision_mrr']:.4f}
- Hybrid legacy rank score: {hybrid['context_precision_mrr']:.4f}
- Reranked legacy rank score: {rerank['context_precision_mrr']:.4f}
- Legacy word overlap: {rerank['faithfulness']:.4f}
- Legacy citation token overlap: {rerank['citation_precision']:.4f}
- Legacy mixed-category refusal score: {rerank['refusal_accuracy']:.4f}
- Mean pipeline latency: {rerank['mean_latency_ms']:.1f} ms

No pass or fail status is assigned to these heuristics. See the source-backed
pilot reports for separate, limited retrieval checks.
"""
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(content)

    return report_path


def main():
    parser = argparse.ArgumentParser(description="Run Ragas benchmark evaluation for Regulatory Hybrid RAG.")
    parser.add_argument("--max-queries", type=int, default=None, help="Limit number of queries evaluated (for fast run).")
    args = parser.parse_args()

    evaluator = RegulatoryRAGEvaluator()
    summary = evaluator.evaluate_all(max_queries=args.max_queries)

    # Save JSON summary
    reports_dir = Path(__file__).resolve().parent / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    json_path = reports_dir / "benchmark_summary.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    # Generate Markdown report
    md_path = reports_dir / "benchmark_report.md"
    generate_markdown_report(summary, md_path)

    # Print Terminal Table
    dense = summary["dense_baseline"]
    hybrid = summary["hybrid_rrf_no_rerank"]
    rerank = summary["hybrid_rrf_plus_reranker"]
    lift = summary["improvements"]

    table = Table(title="Legacy heuristic evaluation (generated corpus)", show_lines=True)
    table.add_column("System Architecture", style="cyan", width=34)
    table.add_column("Legacy rank score", style="magenta", width=24)
    table.add_column("Hit Rate @ 3", style="yellow", width=14)
    table.add_column("Rank score change vs dense", style="green", width=24)

    table.add_row(
        "1. Dense Vector Baseline",
        f"{dense['context_precision_mrr']:.4f}",
        f"{dense['hit_rate_at_3'] * 100:.1f}%",
        "Baseline"
    )
    table.add_row(
        "2. Hybrid RRF (No Rerank)",
        f"{hybrid['context_precision_mrr']:.4f}",
        f"{hybrid['hit_rate_at_3'] * 100:.1f}%",
        f"{((hybrid['context_precision_mrr'] - dense['context_precision_mrr']) / max(0.001, dense['context_precision_mrr'])) * 100:+.1f}%"
    )
    table.add_row(
        "3. Hybrid RRF + Cross-Encoder",
        f"{rerank['context_precision_mrr']:.4f}",
        f"{rerank['hit_rate_at_3'] * 100:.1f}%",
        f"{lift['context_precision_lift_percent']:+.1f}%"
    )
    console.print(table)

    metrics_panel = (
        f"[bold green]Word overlap (not faithfulness):[/bold green] {rerank['faithfulness'] * 100:.1f}%\n"
        f"[bold green]Legacy rank score change:[/bold green] {lift['context_precision_lift_percent']:+.1f}%\n"
        f"[bold green]Citation token overlap:[/bold green] {rerank['citation_precision'] * 100:.1f}%\n"
        f"[bold green]Mixed-category refusal score:[/bold green] {rerank['refusal_accuracy'] * 100:.1f}%\n"
        f"[bold cyan]Full Markdown Report saved to:[/bold cyan] {md_path}\n"
        f"[bold cyan]Full JSON Summary saved to:[/bold cyan] {json_path}"
    )
    console.print(Panel(metrics_panel, title="Legacy heuristics, not acceptance gates", border_style="yellow"))


if __name__ == "__main__":
    main()
