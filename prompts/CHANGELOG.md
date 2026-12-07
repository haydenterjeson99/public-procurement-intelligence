# Process changelog

Each change to a prompt or research tool, why it was made, and the measure it should move. The next batch's row in `eval/scorecard.csv` says whether it did. Newest first.

| Date | Change | Why (evidence) | Expected effect | Result |
|---|---|---|---|---|
| 2026-12-07 | Batch 2: tools/excerpt.py keeps the nearest real meeting header above each excerpt (skips lines that cite earlier minutes) | Batch 1: extraction left 5 dates null; the check filled all 5 from headers outside the excerpts | Dates filled by the check falls toward 0. On the batch 1 minutes it gives the date the check verified for 5 of 5 resolutions | Batch 2 (also the first batch of counties with no Open Book agreement to start from) |
| 2026-12-06 | Batch selection uses only Open Book rows whose description is about orthoimagery | Batch 1 was first drawn from "recent ITS agreements": Jefferson, Madison, Nassau and Niagara turned out to be server rehosting agreements, not imagery. Caught before any run | No batch slot spent on a county with no imagery agreement | Batch 1 |
| 2026-12-06 | Pipeline v2: Sonnet single pass (`baseline.md`) then Opus check of stage, type, parties and duplicates only (`check.md`), replacing Haiku extraction plus full Opus verification | 15-document comparison: the single pass found every amount for a third of the tokens; its errors were stage calls, which Opus fixed. New-county test: Opus added duplicates | Same accuracy as the four roles at about half the tokens; duplicates rejected by the check | Batch 1 |
| 2026-12-06 | Discovery v2: every fetch through `tools/fetch.py` (robots.txt per host, crawl delay, automatic log); start from Open Book contract dates; save files for extraction | Chemung run: 2 requests to an API subdomain before its robots.txt was read; searches were logged by hand; files were not saved for extraction | rule_breaks 0; every fetch logged; extraction can run on discovery's files without refetching | Batch 1: rule_breaks 0, unsupported 0, every fetch logged |
| 2026-12-06 | Discovery v1 first run (Chemung) | Discovery had never run as its own agent | Baseline numbers | yield 0.06, 2 rule breaks, 8 scans, 0 new purchases |
