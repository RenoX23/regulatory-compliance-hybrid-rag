# NBFC abstention score probe

On 2026-12-06, `python -m eval.nbfc_abstention_probe` evaluated the ten authored positive questions in `nbfc_fresh_cases.json` and ten out-of-scope questions in `nbfc_negative_cases.json`. The pinned BGE embedding and reranker models ran on CPU over 20 hybrid candidates per question. The top cross-encoder scores are relevance scores, not calibrated probabilities or claim-support judgments.

The positive scores ranged from **0.0531 to 0.9941**; negative scores ranged from **0.00013 to 0.5719**. The out-of-scope US Federal Reserve capital question scored 0.5719, while the answerable DLG disclosure question scored 0.0531. No single threshold separates these examples without errors. The highest-scoring passage also was not always the labeled passage, even when the labeled passage appeared in the top three in the retrieval evaluation.

This small, contributor-authored, single-source probe is exploratory and not a calibrated evaluation. No production refusal threshold was selected. The source-search API continues to report `evidence_sufficiency: not_assessed` and returns passages rather than legal answers.
