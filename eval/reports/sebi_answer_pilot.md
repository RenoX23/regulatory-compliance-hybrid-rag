# SEBI source-answer pilot

On 2026-12-06, four contributor-authored SEBI questions and four newly authored negative cases were sent to the experimental Groq `openai/gpt-oss-20b` endpoint using the SEBI surveillance snapshot, hybrid retrieval without reranking, and the unchanged system prompt. The cases are in `eval/sebi_retrieval_cases.json` and `eval/sebi_negative_cases.json`.

All four positive questions returned answers and cited the expected page. One answer incorrectly described the trading-window closure as following the financial-results announcement; the cited passage says the restriction runs from the end of the quarter until 48 hours after the results. The same answer also presented pledge restrictions in a way requiring closer legal review. This is another example of a valid citation accompanying a misleading claim. The other answers have not received independent legal review.

Three of four negative cases returned `INSUFFICIENT_EVIDENCE`; the investment-prediction question returned `invalid_citations` and its raw output was suppressed. The median request latency was 865 ms; the first cold request took 17,555 ms. Requests were deliberately spaced 15 seconds apart to reduce rate limits; this spacing is excluded from per-request latency. No token totals or costs were recorded. An earlier concurrent attempt hit a provider rate limit and is not included in these results.

This is a small, non-independent exploration, not a general accuracy estimate or a prompt-injection guarantee. The observed error is a blocker for presenting generated summaries as verified legal guidance.
