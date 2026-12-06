# Session 2 comparison: single pass vs four roles

15 fixed public documents. Each run extracts procurement facts from them. No hand labels: Hayden decided on 2026-12-06 that the tool fills in the facts, not him.

## How a run is scored

`eval/score.py` checks each run two ways.

1. Against the documents (needs no key). Every fact must quote its document. The scorer confirms the quote is in the document and the amount is in the quote. A fact that fails is an unsupported claim. Scans (D01, D15) have no text layer and are not text-checked.
2. Against `reference/key.json`. The key was built by Claude Opus 5.5 in the main session, with every quote checked against the document text. It is a model's reading, not a person's, so agreement with it measures agreement with a careful reference pass, and disagreements are worth reading by hand. Some answers are fixed regardless of who reads: the Open Book rows (D10) are structured data, and D14 (a resolution about murals) has no procurement facts at all.

Reported per run: reference amounts found, extra facts, unsupported claims, facts from D14, payments claimed, stage / amount type / buyer agreement, and how well facts are grouped into procurements.

## Files

- `manifest.csv`: document ID, file, registry source ID, original URL.
- `sha256.txt`: fingerprints of the files in `sources/`. They must not change.
- `sources/`: the 15 public records as fetched on 2026-12-06 (D14 is pages 37 to 38 of a 129-page council packet).
- `reference/key.json`: the reference facts.
- `runs/<date>/`: each run's output.
- `results/<date>.md`: the scored comparison.

Run the scorer:

```bash
.venv/bin/python eval/score.py eval/runs/2026-12-06/*.json
```
