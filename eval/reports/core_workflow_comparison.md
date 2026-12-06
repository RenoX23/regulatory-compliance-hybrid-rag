# Core workflow comparison

The original repository revision `4801dff` and the current pipeline were compared on 2026-12-06 using the same controlled test: one shared dense and sparse retrieval result, reranking disabled, and a mocked generator. The original pipeline returned insufficient evidence without calling the generator, because it compared an RRF score with the reranker threshold. The updated pipeline calls the generator with the retrieved passage and reports no reranker confidence. This is a functional regression test, not an accuracy or latency benchmark.

With reranking disabled, there is no calibrated evidence threshold. A generated response can be irrelevant or unsupported; citation matching does not verify the claim. Empty retrieval still returns insufficient evidence. The existing demonstration corpus consists of project-generated summaries and must not be represented as official source documents.
