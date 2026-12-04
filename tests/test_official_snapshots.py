"""Verify source-backed extraction and page provenance."""

import hashlib
import json
from pathlib import Path

import pymupdf
import pytest

from src.ingestion.official_snapshots import chunk_source_pages, extract_snapshot


def make_source(directory: Path) -> Path:
    path = directory / "example.pdf"
    doc = pymupdf.open()
    doc.new_page().insert_text((50, 50), "First source page")
    doc.new_page().insert_text((50, 50), "Second source page")
    doc.save(path)
    doc.close()
    entry = {"id": "example", "filename": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
             "pages": 2, "title": "Example", "source_url": "https://example.org/source.pdf",
             "status": "historical-reference", "status_note": "Not current"}
    (directory / "manifest.json").write_text(json.dumps([entry]), encoding="utf-8")
    return path


def test_extract_preserves_page_provenance(tmp_path: Path) -> None:
    make_source(tmp_path)
    pages = extract_snapshot(tmp_path, "example")
    assert [p["page_number"] for p in pages] == [1, 2]
    assert "Second source page" in pages[1]["text"]
    assert pages[1]["version_status"] == "historical-reference"
    assert pages[1]["source_url"] == "https://example.org/source.pdf"


def test_extract_rejects_modified_source(tmp_path: Path) -> None:
    source = make_source(tmp_path)
    source.write_bytes(b"modified")
    with pytest.raises(ValueError, match="Source verification failed"):
        extract_snapshot(tmp_path, "example")


def test_extract_rejects_wrong_page_count(tmp_path: Path) -> None:
    make_source(tmp_path)
    manifest_path = tmp_path / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest[0]["pages"] = 3
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="Page count mismatch"):
        extract_snapshot(tmp_path, "example")


def test_chunking_preserves_page_boundaries_and_overlap() -> None:
    pages = [{"source_id": "sample", "page_number": 1, "text": "one two three four five"},
             {"source_id": "sample", "page_number": 2, "text": "six seven"}]
    chunks = chunk_source_pages(pages, chunk_size=3, overlap=1)
    assert [c["text"] for c in chunks] == ["one two three", "three four five", "six seven"]
    assert [c["page_number"] for c in chunks] == [1, 1, 2]
    assert len({c["chunk_id"] for c in chunks}) == 3


def test_chunking_rejects_invalid_overlap() -> None:
    with pytest.raises(ValueError, match="overlap"):
        chunk_source_pages([], chunk_size=2, overlap=2)
