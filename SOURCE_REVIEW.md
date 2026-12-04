# Source review

Review date: 2026-12-04.

The current corpus is generated from text in `src/ingestion/corpus_data.py`. The generated PDF page numbers are not page numbers in original regulatory publications. Do not describe the current corpus as official PDFs or use its citations as proof of current law.

Candidate official sources for a narrower corpus:

- [RBI FAQ on Default Loss Guarantee in Digital Lending](https://www.rbi.org.in/commonman/Upload/English/FAQs/PDFs/FAQONDEFAULTLOSSGUARANTEEINDIGITALLENDING.pdf), updated 2024-11-05. The FAQ identifies the 2023 guidelines it explains. Its current applicability and subsequent changes require verification before use.
- [RBI notice on KYC compliance](https://www.rbi.org.in/Scripts/BS_CircularIndexDisplay.aspx?Id=13171), dated 2025-11-28, states that the 2016 KYC master direction was repealed. This demonstrates why an older KYC document cannot be presented as current without tracking replacement directions and applicability.

These are candidates, not an ingested or validated corpus. Before indexing, save the source bytes and SHA-256, verify document identity and dates, document applicable amendments, and review extracted passages and page references against the source.
