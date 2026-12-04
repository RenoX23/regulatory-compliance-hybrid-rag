# Source review

Review date: 2026-12-04.

The current corpus is generated from text in `src/ingestion/corpus_data.py`. The generated PDF page numbers are not page numbers in original regulatory publications. Do not describe the current corpus as official PDFs or use its citations as proof of current law.

Candidate official sources for a narrower corpus:

- [RBI FAQ on Default Loss Guarantee in Digital Lending](https://www.rbi.org.in/commonman/Upload/English/FAQs/PDFs/FAQONDEFAULTLOSSGUARANTEEINDIGITALLENDING.pdf), updated 2024-11-05. The FAQ identifies the 2023 guidelines it explains. Its current applicability and subsequent changes require verification before use.
- [RBI notice on KYC compliance](https://www.rbi.org.in/Scripts/BS_CircularIndexDisplay.aspx?Id=13171), dated 2025-11-28, states that the 2016 KYC master direction was repealed. This demonstrates why an older KYC document cannot be presented as current without tracking replacement directions and applicability.

These are candidates, not an ingested or validated corpus. Before indexing, save the source bytes and SHA-256, verify document identity and dates, document applicable amendments, and review extracted passages and page references against the source.

## NBFC snapshot follow-up

On 2026-12-04, the RBI's [NBFC credit directions page](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12957&Mode=0) identified its consolidated version as updated 2026-07-15. It references amendments dated [2026-02-13](https://www.rbi.org.in/scripts/FS_Notification.aspx?Id=13293&Mode=0&fn=14) and [2026-07-15](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=13561). The indexed research snapshot is the RBI-linked PDF for that consolidated version. RBI also lists a [draft amendment](https://www.rbi.org.in/scripts/bs_viewcontent.aspx?Id=5135); a draft is not treated as an enacted change. This is a dated source check, not a guarantee that no subsequent changes or other applicable instruments exist. Linked annexes and cross-referenced directions are not included in the snapshot corpus.
