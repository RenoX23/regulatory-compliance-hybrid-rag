"""Check the integrity of locally stored official source snapshots."""

import hashlib
import json
from pathlib import Path


def verify_manifest(directory: Path) -> list[str]:
    """Return integrity errors for the source manifest and its local files."""
    manifest = json.loads((directory / "manifest.json").read_text(encoding="utf-8"))
    if not isinstance(manifest, list) or not manifest:
        return ["Manifest must contain at least one source."]

    errors = []
    seen = set()
    for entry in manifest:
        filename = entry.get("filename", "")
        if not isinstance(filename, str) or not filename or Path(filename).name != filename or "\\" in filename:
            errors.append(f"Invalid source filename: {filename!r}")
            continue
        if filename in seen:
            errors.append(f"Duplicate source filename: {filename}")
            continue
        seen.add(filename)
        path = directory / filename
        if path.is_symlink() or not path.is_file():
            errors.append(f"Missing or unsafe source: {filename}")
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != entry.get("sha256"):
            errors.append(f"SHA-256 mismatch: {filename}")
    return errors


if __name__ == "__main__":
    failures = verify_manifest(Path(__file__).resolve().parent)
    if failures:
        raise SystemExit("\n".join(failures))
    print("Source snapshot hashes verified.")
