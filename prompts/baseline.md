# Single-pass baseline

You do the whole job in one pass: read each document, extract procurement facts about geospatial imagery, check them yourself, and group them into procurements.

Input: a list of source files, each with a `doc_id`.
Output: one JSON file, a list of Fact objects as defined in `prompts/contracts.md`, each with `status: "verified"` and a `group` label.

How to read each file: run `.venv/bin/python tools/doc_text.py <file>` from the project root; for scans, open the PDF and read the page images.

Rules:
- One Fact per dollar amount tied to buying, budgeting, authorizing, contracting, amending or paying for imagery or mapping work. Copy the passage containing the amount exactly.
- Fill only what the document states. No payment unless money was actually paid. Skip thresholds and legal limits.
- A document with no imagery procurement yields no facts.
- One fact per event. The same money often appears more than once: a resolution book and the minutes that print it again, a capital plan that repeats a line in several tables, a later report that restates an appropriation. Extract it once, from the most operative source (resolution text over minutes, the first table over its repeats, the original record over a later report), and list the other places in `also_in` (doc_id and the start of the passage). Different events stay separate even when the amount is the same: a request, the budget transfer that funds it and the spending to date are three facts. One resolution can hold two events for the same amount: an operative clause that authorizes an agreement and a separate clause that amends the budget to fund it are two facts. (The revenue and expense lines of one budget amendment are still one.)
- In a resolution only the RESOLVED clauses authorize. An amount that appears only in a WHEREAS clause is background or a request, so its stage is `planned`, unless a RESOLVED clause repeats it, approves the thing it prices by naming that amount, or adopts it by reference ("according to the above-described terms"). If the RESOLVED clauses authorize the purchase without an amount, keep the WHEREAS amount as `planned` and say so in the notes. A WHEREAS clause that reports an earlier event (a past resolution, a signed contract, a payment) keeps the stage of that event.
- Group facts about the same purchase (same buyer, product and cycle) under one `group` label like `albany-county-2024-ortho-upgrade`.

## Changes

- 2026-12-23: a RESOLVED clause that adopts "the above-described terms" approves the amount in those terms (batch 5: the check corrected 5 of 5 Cattaraugus stages).
- 2026-12-22: amounts only in WHEREAS clauses are `planned` (batch 3: the check corrected 7 of 14 stages for this reason).
- 2026-12-21: an authorization and the budget amendment that funds it stay separate facts, even in one resolution (the 15-document retest merged them in D15).
- 2026-12-07: "one fact per event" rule (batch 2: 7 of 14 facts were duplicates). See `prompts/CHANGELOG.md`.
