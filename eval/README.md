# Labeling set for the Session 2 comparison

15 public documents, labeled by hand by Hayden before any model run. The labels are the answer key for both the single-pass baseline and the four-role workflow.

## How to label

1. Open a sheet in `eval/docs/` (D01.md to D15.md). Each one links to its file in `eval/sources/`.
2. Read the document. For each procurement fact it states, fill in one "Fact" block. A fact is one amount, or one event, tied to one stage. A resolution that authorizes $41,000 to ITS and $9,700 from Bethlehem has at least two facts.
3. Write only what the document itself says. If you know something from another document, leave it out of this one. Blank is a valid answer.
4. If the document has no imagery procurement facts, tick the box at the top and leave the blocks empty.
5. Copy text into `passage` exactly as written (a phrase is enough), so the scoring can check it.

Scanned documents (D01, D15) have no text layer. Read the images.

## Fields

| Field | What to write |
|---|---|
| stage | One of: `planned`, `budgeted`, `solicited`, `approved`, `awarded`, `contracted`, `amended`, `paid`, `delivered` |
| buyer | Who is spending the money (the government paying) |
| seller | Who the buyer pays or contracts with directly (for these documents often NYS ITS, not a vendor) |
| vendor | The company doing the work, only if the document names one |
| product | What is bought, in the document's words (for example "0.5-ft orthoimagery") |
| service_area | Where the work covers, if stated |
| amount | Number only, as written, no $ or commas (41000) |
| amount_type | One of: `estimate`, `appropriation`, `budget_amendment`, `authorization_ceiling`, `contract_amount`, `amendment`, `payment`, `contribution_ceiling`, `other` |
| date | YYYY-MM-DD; partial dates are fine (2024-02, 2024) |
| date_type | One of: `letter`, `introduced`, `adopted`, `approved`, `start`, `end`, `due`, `flight`, `other` |
| identifier | Resolution, contract or file number, if stated (X000827, Res 80 of 2021) |
| passage | Short exact quote that supports the fact |
| notes | Anything odd: conflicts, unclear wording, a figure you are unsure about |

## Stage guide

- `planned`: a commitment letter, intent, or a future flight or purchase mentioned without approval.
- `budgeted`: money set aside in a budget or a budget amendment.
- `approved`: a board or legislature authorizes the spending (resolution adopted, or a resolution's "authorized" clause).
- `contracted`: a contract or agreement exists with an amount (Open Book rows, signed agreements). An unsigned draft agreement is still `contracted` with a note "draft".
- `amended`: a change to an existing contract (extension, added money).
- `paid`: money actually paid. Never infer this from an award or contract.

## After labeling

Tell Claude the sheets are done. Session 2 then runs the single-pass baseline and the four roles on the same 15 files and scores them against these sheets.

## Files

- `manifest.csv`: document ID, file, registry source ID, original URL.
- `sha256.txt`: fingerprints of the files in `sources/`. The files must not change after labeling.
- `sources/`: the 15 public records, copied as fetched on 2026-12-06 (D14 is pages 37 to 38 cut from a 129-page council packet).
