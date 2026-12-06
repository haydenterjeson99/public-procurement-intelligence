# Public procurement intelligence

What New York public agencies buy in geospatial imagery, from whom, for how much, and what they plan to buy next. Every number links to the public record it came from.

The plan is in [docs/plan.md](docs/plan.md) (copied from the Google Doc "Public Procurement Intelligence", 1W_ZP1dyASiOkY94RYN0yAe1TJVTjGMA42qzOFvkgtso).

## Status

Session 1 (trace one procurement, build the source registry) is done and waiting for review. Pilot: Albany County, City of Albany, Town of Bethlehem. First trace: [Albany County's 2024 orthoimagery upgrade](docs/trace-albany-county-2024-ortho-upgrade.md). Details in [docs/run-log.md](docs/run-log.md).

## Layout

- `docs/plan.md`: project plan and the implementation prompt.
- `docs/pilot.md`: pilot scope (jurisdictions, date range, vocabulary, exclusions) and why.
- `docs/trace-*.md`: end-to-end traces of single procurements.
- `registry/sources.csv`: every source checked, with URL, type, access notes and date checked.
- `registry/searches.csv`: search strings tried and what they returned.
- `registry/leads.csv`: unresolved leads, including records that look FOIL-only.
- `tools/`: Legistar search and matter-dump scripts (Python standard library).
- `data/snapshots/`: small public data snapshots, dated. Raw downloads go in `data/raw/`, which is not committed.
- `docs/run-log.md`: factual run log kept by Claude.
- `docs/journal-notes.md`: draft notes for Hayden's own journal entries.

## Journal

Dated entries below are written by Hayden.
