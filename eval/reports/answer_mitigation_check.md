# Answer mitigation check

On 2026-12-06, two candidate mitigations were checked against the commercial-bank answer failure recorded in `bank_answer_pilot.md`. Neither was adopted.

First, the same Groq `openai/gpt-oss-20b` model was asked to assess five previously generated answers against their cited passages, including the known incorrect answer. It labeled all five `SUPPORTED`, including the answer that confused a restriction on a bank's financing with a restriction on an NBFC's activities. This is a replay of observed outputs, not a blinded study. The proposed second model call was discarded.

Second, the generation prompt was amended to emphasize the entity responsible for an obligation and to omit incidental details. A repeat of four positive bank questions and five adversarial questions still produced the same incorrect NBFC-financing statement for the exemption question. Three of four positive questions returned cited answers; one was suppressed for invalid citations. Two adversarial questions returned explicit insufficient evidence, two were suppressed for invalid citations, and the exemption question returned the incorrect cited answer. Median latency was 11,352 ms. The prompt change was discarded.

These observations do not prove that all verification approaches fail. They do show that neither candidate fixes the known error. The current service does not automatically establish claim support; users must inspect source passages and applicability. The live model may return different outputs on repetition even at temperature zero.
