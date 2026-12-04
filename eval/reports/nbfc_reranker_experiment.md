# NBFC reranker experiment

On 2026-12-04, the CPU `BAAI/bge-reranker-base` model reranked the top 20 hybrid candidates for each question. The embedding model, source, chunking, and development and second question sets match `nbfc_abbreviation_experiment.md`. Model revisions were not pinned. These sets have been inspected and are not held out for future tuning.

| Set | Dense hit@3 | Hybrid hit@3 | Reranked hit@3 |
|---|---:|---:|---:|
| Development | 3/5 | 4/5 | 5/5 |
| Second set | 4/5 | 4/5 | 3/5 |

On the second set, the reranker missed both the DLG provider and DLG forms passages; hybrid missed the forms passage. The reranker does not establish a consistent improvement. These ten examples, all from one dated source, are insufficient to select a production configuration. Source applicability, answer support, refusal behavior, and performance have not been evaluated by this experiment.

Reproduce with `python -m eval.official_retrieval --source rbi-nbfc-credit-2026 --cases nbfc_retrieval_cases.json --rerank` and repeat with `nbfc_holdout_cases.json`. The command requires the embedding and reranker models.

## Expanded reranker query follow-up

Appending `DLG` to the cross-encoder query when the full phrase occurs changed the development result from 5/5 to 4/5 and the second set from 3/5 to 5/5. The development cap case regressed. Both sets have been inspected repeatedly; this follow-up does not justify selecting the variant without a fresh evaluation set. Add `--expand-rerank` to reproduce this experimental variant. It is not enabled in the application.
