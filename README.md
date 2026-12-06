# Public procurement intelligence

What New York public agencies buy in geospatial imagery, from whom, for how much, and what they plan to buy next. Every number links to the public record it came from.

The plan is in [docs/plan.md](docs/plan.md) (copied from the Google Doc "Public Procurement Intelligence", 1W_ZP1dyASiOkY94RYN0yAe1TJVTjGMA42qzOFvkgtso).

## Status

- Session 1 (trace one procurement, build the source registry): done, waiting for review. Pilot: Albany County, City of Albany, Town of Bethlehem. First trace: [Albany County's 2024 orthoimagery upgrade](docs/trace-albany-county-2024-ortho-upgrade.md).
- Session 2, pipeline half: schema, loader and tests done. The warehouse holds 31 verified events from Albany County, Warren County and Open Book.
- Session 2, role comparison: done, waiting for review. A single Sonnet pass and the four-role pipeline (Haiku extraction, Opus verification, Sonnet integration) both found all 33 reference amounts on 15 documents with no unsupported claims. Opus verification got every stage and buyer right; the single pass missed 4 stages for a third of the tokens. Results: [eval/results/2026-12-06.md](eval/results/2026-12-06.md).

Details in [docs/run-log.md](docs/run-log.md).

## Setup and refresh

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python pipeline/build.py                       # rebuild build/warehouse.duckdb and build/export/*.parquet
.venv/bin/python -m unittest discover -s tests -v        # tests (fixtures never reach build/)
```

Query it:

```bash
.venv/bin/python -c "import duckdb; print(duckdb.connect('build/warehouse.duckdb', read_only=True).sql('SELECT * FROM contracts ORDER BY term_start'))"
```

Column definitions: [docs/data-dictionary.md](docs/data-dictionary.md).

## Layout

- `docs/plan.md`: project plan and the implementation prompt.
- `docs/pilot.md`: pilot scope (jurisdictions, date range, vocabulary, exclusions) and why.
- `docs/trace-*.md`: end-to-end traces of single procurements.
- `registry/sources.csv`: every source checked, with URL, type, access notes and date checked.
- `registry/searches.csv`: search strings tried and what they returned.
- `registry/leads.csv`: unresolved leads, including records that look FOIL-only.
- `schema/schema.sql`: warehouse schema. `pipeline/build.py`: loader. `tests/`: pipeline tests.
- `data/verified/`: hand-checked facts with citations (YAML) and import rules.
- `eval/`: the 15-document labeling set for the Session 2 model comparison.
- `tools/`: Legistar search and matter-dump scripts (Python standard library).
- `data/snapshots/`: small public data snapshots, dated. Raw downloads go in `data/raw/`, which is not committed.
- `docs/run-log.md`: factual run log kept by Claude.
- `docs/journal-notes.md`: draft notes for Hayden's own journal entries.

## Journal

Dated entries below are written by Hayden.
