# New-county test, 2026-12-06

The Session 2 pipeline (one Sonnet pass, then an Opus check) ran on four documents from counties not researched before: Erie County's imagery RFP, its February 12, 2026 committee agenda, an excerpt of the February 26, 2026 Legislature minutes, and the NYS Contract Reporter's list of recently closed imagery bids (two Rockland County ads). Run outputs: `eval/runs/2026-12-06-new-counties/`.

The reference here is the hand-checked record in `data/verified/erie-county.yaml` and `rockland-county.yaml`, written before the runs and by the main session (Claude Opus 5.5), so it is a model-made reference too.

| | Sonnet pass | After Opus check |
|---|---|---|
| Facts output | 5 | 7 |
| Reference facts found (4) | 4 | 4 |
| Facts the reference missed | 1 | 1 |
| Duplicates | 0 | 2 |
| Wrong amount type | 1 | 0 |
| Passages not in the document | 0 | 0 |

Tokens and time: Sonnet 68,901 tokens, 22 s. Opus 78,810 tokens, 73 s.

What happened:
- Both runs found the RFP (issued 2025-12-05, due 2025-12-22), the $811,668 authorization (Resolution 26 of 2026, adopted 2026-02-26) and both Rockland solicitations with their dates.
- Both runs extracted the $811,688 carry-forward in the same resolution, which the hand-checked record had left out. It was added to the record as a budget amendment.
- Sonnet called the carry-forward an appropriation and named EagleView on it; Opus corrected it to a budget amendment with no payee.
- Opus added two facts that repeat ones already present: an "awarded" fact from the WHEREAS clause "the project award is up to $811,668" (the same authorization) and a second solicitation built from the resolution's mention of the RFP (which gives a different RFP number, #2025-037VF). Counting the same money twice is the error the warehouse is built to prevent; Integration would need to merge these.
- Opus flagged three inconsistencies in the county's own text: the two RFP numbers, the $20 gap between $811,668 and $811,688, and arithmetic in an unrelated budget table.

Discovery: these documents were found by the main session (Contract Reporter search and web search), so the Discovery role is still untested as a separate agent.
