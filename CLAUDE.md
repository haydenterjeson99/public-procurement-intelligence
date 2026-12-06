# Public procurement intelligence

Tracks New York public spending on geospatial imagery from public records. Plan and implementation prompt: `docs/plan.md`. Work in the sessions it defines and stop for Hayden's review at the end of each.

## Rules
- Public records only. Hayden worked for an imagery vendor (Near Space Labs): nothing non-public from that job goes into the data, prompts or the choice of what to research.
- Every published fact carries source URL, date checked and the supporting passage or page.
- Keep estimates, appropriations, award ceilings, amendments and payments distinct. Never infer a payment from an award.
- A lead you cannot verify stays in `registry/leads.csv` as unresolved.
- FOIL: no requests for now (decided 2026-12-06). Log records that look FOIL-only as leads and don't draft or suggest requests. If Hayden later asks for one, Claude drafts it and also sends the email or submits the portal form; Hayden does not handle FOIL paperwork.
- Follow each site's terms of use and robots.txt; record sources that forbid automated access.
- The README journal is Hayden's own writing. Claude keeps `docs/run-log.md` (facts) and drafts `docs/journal-notes.md`.
- No money changes hands (decided 2026-12-06). Hayden pays for nothing: no paid data, subscriptions, APIs or record fees. The site is free to viewers: no paywall, donations or checkout. Tracking what governments pay for is the point and stays in scope.
- No hand labeling (decided 2026-12-06). Hayden will not label documents; the tool extracts the facts. Evaluations use automatic source checks and a model-made reference key, labeled as such.
- Licenses (decided 2026-12-06): MIT for code (`LICENSE`), CC BY 4.0 for compiled data (`LICENSE-DATA.md`). The map is public on Cloudflare Pages. The GitHub repo is public (Hayden asked, 2026-12-06), so everything committed here is visible to anyone.
- Writing rules from the global CLAUDE.md apply (no AI patterns, no em dashes).

## Housekeeping
Commit in small steps and push at the end of each piece of work.
