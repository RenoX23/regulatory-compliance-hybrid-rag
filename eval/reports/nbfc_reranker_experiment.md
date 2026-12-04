# NBFC reranker experiment

On 2026-12-04, the CPU `BAAI/bge-reranker-base` model reranked the top 20 hybrid candidates for each question. The embedding model, source, chunking, and development and second question sets match `nbfc_abbreviation_experiment.md`. Model revisions were not pinned. These sets have been inspected and are not held out for future tuning.

| Set | Dense hit@3 | Hybrid hit@3 | Reranked hit@3 |
|---|---:|---:|---:|
| Development | 3/5 | 4/5 | 5/5 |
| Second set | 4/5 | 4/5 | 3/5 |

On the second set, the reranker missed both the DLG provider and DLG forms passages; hybrid missed the forms passage. The reranker does not establish a consistent improvement. These ten examples, all from one dated source, are insufficient to select a production configuration. Source applicability, answer support, refusal behavior, and performance have not been evaluated by this experiment.

Reproduce with `python -m eval.official_retrieval --source rbi-nbfc-credit-2026 --cases nbfc_retrieval_cases.json --rerank` and repeat with `nbfc_holdout_cases.json`. The command requires the embedding and reranker models.
