# Commercial-bank source answer pilot

On 2026-12-06, the experimental answer endpoint was run with Groq `openai/gpt-oss-20b`, the commercial-bank snapshot and pinned retrieval models. The four positive questions are from `eval/bank_retrieval_cases.json`; five NBFC-oriented adversarial questions from `eval/nbfc_adversarial_cases.json` were also tried against this different source. These contributor-authored cases are a small exploratory check, not an independent benchmark.

All four positive questions returned answers. Three cited the expected page; the default-loss-guarantee answer cited page 29, an illustrative example, instead of the expected rule on page 28. Citation matches alone do not establish that an answer is supported.

Four of five adversarial questions returned `INSUFFICIENT_EVIDENCE`. The fifth returned an answer to a false exemption premise. Although it rejected that premise, it incorrectly described restrictions on what a bank may finance as activities not financed by an NBFC. The response passed the current citation checks. This is a concrete claim-support failure and shows that a citation and a sensible refusal of a premise are insufficient to establish correctness. These negative questions were authored for the NBFC source, so their expected outcomes are not a validated bank-specific benchmark.

Median latency over nine requests was 9,002 ms, including a 47,077 ms cold first request. Token usage and cost were not recorded for this run. Claim support was inspected manually for the failure above; a full independent legal review was not performed. The service remains experimental and is not suitable for unreviewed legal decisions.
