# The research loop

In Claude Code, `/keep-searching` runs this loop from wherever it stopped. `tools/where_we_are.py` shows the state of it, and `docs/next.md` says what comes next.

Each batch of counties is researched with the current prompts and tools, scored the same way every time, and reviewed. The review picks one change to the process, says what it should improve, and the next batch measures whether it did. The aim is a research process whose accuracy is measured, not assumed.

## One batch

1. Pick: take the next 3 to 5 jurisdictions from `registry/queue.csv`. Mix publishing systems and sizes. Check each site with `tools/fetch.py robots` first; a county whose site refuses agents is still worth a run (it measures how much the state records alone give) but should not be the whole batch.
2. Discover: one Discovery agent per jurisdiction (`prompts/discovery.md`), in parallel, writing to `eval/runs/<batch>/<slug>/`.
3. Extract: one single-pass agent (`prompts/baseline.md`) over every document the discovery runs saved with text, writing `extracted.json`.
4. Check: one Opus agent (`prompts/check.md`) rereads each fact's document for stage, amount type, parties and duplicates only, writing `checked.json`.
5. Load: the main session writes the checked facts it accepts into `data/verified/<county>.yaml` with their quotes. The build checks every quote against the document text and refuses a quote it cannot find.
6. Score: `.venv/bin/python tools/score_batch.py eval/runs/<batch>` appends one row per jurisdiction and role to `eval/scorecard.csv`.
7. Review: write `eval/results/<batch>.md`: what each role got wrong, with examples, and the one change for the next batch. Record the change in `prompts/CHANGELOG.md` with the measure it should move.
8. Regression: if extraction or check prompts changed, rerun them on the fixed 15-document set (`eval/README.md`) and confirm nothing that passed before now fails.

## What is measured

Columns in `eval/scorecard.csv`:

| Measure | Why |
|---|---|
| searches, fetches, blocked | effort and how much of the web is closed |
| rule_breaks | requests to a host before its robots.txt was read, or to a blocked path. Must be 0; fetch.py makes this hard to break |
| useful_sources, yield | sources rated useful per search: is discovery getting better at finding records |
| scans | documents with no text layer: the case for OCR |
| facts_extracted | what extraction proposed |
| unsupported | facts whose quote or amount is not in the document text. Must be 0 |
| corrected, rejected | what the check changed. Falling numbers mean extraction is improving; a sudden rise means a new kind of document |
| facts_loaded | facts that reached the database |
| new_purchases | purchases not already known from Open Book: the value a county run adds |
| tokens, minutes | cost |

Accuracy without hand labels: every fact is checked against the document text by code (quote present, amount in quote), and a second, stronger model rereads the judgment calls (stage, type, parties). Disagreements between the two are listed in the review, and they are where process changes come from.

## Rules for changing the process

- One change per batch where possible, so a change in the numbers can be traced to it.
- Write the expected effect before the batch runs ("rule_breaks to 0", "fewer duplicate facts from budget tables").
- Keep the old prompt version in the file's Changes section; never rewrite history in the scorecard.
- A change that makes the 15-document regression set worse is rolled back.
