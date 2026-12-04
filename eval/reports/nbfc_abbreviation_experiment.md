# NBFC abbreviation experiment

On 2026-12-04 the sparse query path was changed to add `DLG` when a question contains the complete phrase `default loss guarantee`. Dense inputs and indexed text were unchanged. The existing five NBFC pilot questions were used for development. A second five-question set was written before the change; its baseline was measured before the change. Both sets and their results have now been inspected and should not be treated as unseen test data in later tuning.

| Set | Dense hit@3 | Hybrid before | Hybrid after |
|---|---:|---:|---:|
| Development | 3/5 | 3/5 | 4/5 |
| Second set | 4/5 | 4/5 | 4/5 |

The development invocation case improved, but the DLG cap case still missed. The second set still missed the DLG forms case. These ten questions are too few to support a general accuracy claim. Both runs used `BAAI/bge-small-en-v1.5` on CPU and the same dated source and chunking as `nbfc_retrieval_pilot.md`; model revision was not pinned. The source is not a guarantee of current law.

A follow-up on the development set found all 5 expected passages within the first 20 hybrid candidates, including the cap passage. The remaining cap miss is therefore a ranking failure within that candidate set for this query, rather than evidence that the passage was absent from the top 20. This observation does not establish candidate recall on other queries.

With shorter 120-word chunks and 30-word overlap, hybrid hit@3 changed to 1/5 on the development set and 5/5 on the second set; candidate hit@20 was 5/5 on both. The 250-word default remains in place because this variation regressed the development set. Reproduce with `--chunk-size 120 --overlap 30` on the two commands in the reranker experiment report, omitting `--rerank`.
