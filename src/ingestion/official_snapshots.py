"""Extract page-level passages from explicitly selected official snapshots.

This preparation path does not write to the application's existing indexes.
"""

import json
from pathlib import Path

from corpus.verify import verify_manifest
from src.ingestion.pdf_parser import RegulatoryPDFParser


def extract_snapshot(directory: Path, source_id: str) -> list[dict]:
    """Extract page-bounded text with source provenance after hash verification."""
    errors = verify_manifest(directory)
    if errors:
        raise ValueError("Source verification failed: " + "; ".join(errors))
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    matches = [entry for entry in manifest if entry.get("id") == source_id]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one source with id: {source_id}")
    source = matches[0]
    pages = RegulatoryPDFParser().extract_pages(directory / source["filename"])
    if len(pages) != source["pages"]:
        raise ValueError(f"Page count mismatch: {source_id}")
    return [
        {
            "source_id": source_id,
            "title": source["title"],
            "source_url": source["source_url"],
            "source_sha256": source["sha256"],
            "version_status": source["status"],
            "version_note": source["status_note"],
            "page_number": page.page_number,
            "text": page.text.strip(),
        }
        for page in pages if page.text.strip()
    ]


def chunk_source_pages(pages: list[dict], chunk_size: int = 250, overlap: int = 30) -> list[dict]:
    """Split pages into bounded word windows without crossing page boundaries."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Require chunk_size > 0 and 0 <= overlap < chunk_size")
    chunks = []
    for page in pages:
        words = page["text"].split()
        start = 0
        while start < len(words):
            end = min(start + chunk_size, len(words))
            chunk = {**page, "text": " ".join(words[start:end])}
            chunk["chunk_id"] = f"{page['source_id']}-p{page['page_number']}-w{start}"
            chunks.append(chunk)
            if end == len(words):
                break
            start = end - overlap
    return chunks
