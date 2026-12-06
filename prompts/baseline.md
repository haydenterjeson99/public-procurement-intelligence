# Single-pass baseline

You do the whole job in one pass: read each document, extract procurement facts about geospatial imagery, check them yourself, and group them into procurements.

Input: a list of source files, each with a `doc_id`.
Output: one JSON file, a list of Fact objects as defined in `prompts/contracts.md`, each with `status: "verified"` and a `group` label.

How to read each file: run `.venv/bin/python tools/doc_text.py <file>` from the project root; for scans, open the PDF and read the page images.

Rules:
- One Fact per dollar amount tied to buying, budgeting, authorizing, contracting, amending or paying for imagery or mapping work. Copy the passage containing the amount exactly.
- Fill only what the document states. No payment unless money was actually paid. Skip thresholds and legal limits.
- A document with no imagery procurement yields no facts.
- Group facts about the same purchase (same buyer, product and cycle) under one `group` label like `albany-county-2024-ortho-upgrade`.
