"""Integrity checks for source snapshots."""

import hashlib
import json
from pathlib import Path

from corpus.verify import verify_manifest


def test_manifest_detects_changed_source(tmp_path: Path) -> None:
    source = tmp_path / "source.pdf"
    source.write_bytes(b"original")
    manifest = [{"filename": source.name, "sha256": hashlib.sha256(b"original").hexdigest()}]
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

    assert verify_manifest(tmp_path) == []
    source.write_bytes(b"changed")
    assert verify_manifest(tmp_path) == ["SHA-256 mismatch: source.pdf"]


def test_manifest_rejects_path_traversal(tmp_path: Path) -> None:
    (tmp_path / "manifest.json").write_text(
        json.dumps([{"filename": "../source.pdf", "sha256": "unused"}]), encoding="utf-8"
    )
    assert verify_manifest(tmp_path) == ["Invalid source filename: '../source.pdf'"]
