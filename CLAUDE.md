# Public procurement intelligence

Tracks New York public spending on geospatial imagery from public records. Plan and implementation prompt: `docs/plan.md`. Work in the sessions it defines and stop for Hayden's review at the end of each.

## Rules
- Public records only. Hayden worked for an imagery vendor (Near Space Labs): nothing non-public from that job goes into the data, prompts or the choice of what to research.
- Every published fact carries source URL, date checked and the supporting passage or page.
- Keep estimates, appropriations, award ceilings, amendments and payments distinct. Never infer a payment from an award.
- A lead you cannot verify stays in `registry/leads.csv` as unresolved.
- FOIL: log records that look FOIL-only as leads. Ask Hayden before filing anything.
- Follow each site's terms of use and robots.txt; record sources that forbid automated access.
- The README journal is Hayden's own writing. Claude keeps `docs/run-log.md` (facts) and drafts `docs/journal-notes.md`.
- Repo stays private until Hayden picks code and data licenses.
- Writing rules from the global CLAUDE.md apply (no AI patterns, no em dashes).

## Housekeeping
Commit in small steps and push at the end of each piece of work.
