# Official source snapshots

This directory contains source snapshots and provenance, separate from the generated demonstration corpus currently used by the app. The manifest records the source, SHA-256 and version caveat. A matching hash confirms file identity, not the continuing validity or legal accuracy of its contents.

The 2024 RBI FAQ is retained as a **historical reference**, not an authoritative statement of current requirements. It is not yet indexed by the application. Before using a document for answers, review its applicability, amendments and extracted passages against the official source.

The 2025 digital lending directions snapshot is watermarked **Withdrawn** on all 24 pages. It is a historical snapshot, not current guidance, and is not indexed by the application.

The NBFC credit facilities directions are an RBI snapshot updated 15 July 2026. They apply to a specific regulated-entity category; later amendments and linked annexes still need review. This file is not indexed by the application.

The commercial-bank credit facilities directions are an RBI snapshot updated 1 October 2026. They apply to commercial banks and are selectable in experimental API search; linked annexes and later changes require review.

Run `python corpus/verify.py` to verify the snapshots against their recorded SHA-256 hashes.
