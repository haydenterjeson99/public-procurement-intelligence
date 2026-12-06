# Public procurement intelligence

What New York public agencies buy in geospatial imagery, from whom, for how much, and what they plan to buy next. Every number links to the public record it came from.

The database is the product; the map is a view of it. Where to read the database and how it is set up: [DATABASE.md](DATABASE.md).

The plan is in [docs/plan.md](docs/plan.md) (copied from the Google Doc "Public Procurement Intelligence", 1W_ZP1dyASiOkY94RYN0yAe1TJVTjGMA42qzOFvkgtso).

## Status

- Session 1 (trace one procurement, build the source registry): done, waiting for review. Pilot: Albany County, City of Albany, Town of Bethlehem. First trace: [Albany County's 2024 orthoimagery upgrade](docs/trace-albany-county-2024-ortho-upgrade.md).
- Session 2, pipeline half: schema, loader and tests done. The warehouse holds 37 verified events from Albany County, Warren County and Open Book.
- Session 2, role comparison: done, waiting for review. A single Sonnet pass and the four-role pipeline (Haiku extraction, Opus verification, Sonnet integration) both found all 33 reference amounts on 15 documents with no unsupported claims. Opus verification got every stage and buyer right; the single pass missed 4 stages for a third of the tokens. Results: [eval/results/2026-12-06.md](eval/results/2026-12-06.md).

- Session 3 (the map): done, waiting for review. A local map of all 62 counties, 995 cities and towns and 532 villages from NYS civil boundaries (March 2026). Pick a county to see its municipalities, with villages drawn inside their towns. Click a place for its records, kept apart by role: buyer, contributor and service area. Also separate views for awards and upcoming opportunities, summary tables, and a table alternative to the map.

- After Session 3 (2026-12-06): the NYS Contract Reporter was searched for imagery bids (none open; two Rockland County bids closed in October and November 2026). Erie County added: its 2025 RFP and the $811,668 EagleView authorization (Resolution 26 of 2026). The Session 2 pipeline was tested on these new documents: [results](eval/results/2026-12-06-new-counties.md). The map now follows Hayden's brand guide (`site/brand.css`, copied from `~/Projects/brand-guide`).

- 2026-12-06, later: side panel rebuilt, Database tab, CSV exports and a ledger so the database never loses a record ([DATABASE.md](DATABASE.md)); weekly Contract Reporter check as a GitHub Action; Discovery role tested on Chemung County ([results](eval/results/2026-12-06-discovery.md)); Vermont scoped ([docs/vermont-scope.md](docs/vermont-scope.md)).

Completed: everything above. Live map: https://public-procurement-intelligence.pages.dev (Cloudflare Pages, free plan; see [docs/publishing.md](docs/publishing.md)). Proposed, not built: more counties, county bid pages, OCR for scans, a state config so a second state fits, Vermont.

Details in [docs/run-log.md](docs/run-log.md).

## Coverage

Reviewed in part: Albany County (Legistar titles 2020 to 2026), City of Albany and Town of Bethlehem (agenda keyword search), Warren County (three resolutions), Erie County (RFP and 2026 Legislature minutes), Rockland County (Contract Reporter listings only; its sites refuse scripted downloads), statewide Open Book (ITS revenue agreements over $25,000 and the named vendors) and the NYS Contract Reporter (open ads and the closed ads it still lists). Ulster County's site blocks automated access. Every other county and municipality is labeled "Not reviewed" on the map. No imagery bid was open on the Contract Reporter on 2026-12-06; county bid pages and BidNet Direct are not searched yet. The only payment records are the state's payments to Sanborn on C000567 and C000835; no county or city payment has been found.

## Setup and refresh

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python pipeline/build.py                       # rebuild the warehouse, Parquet exports and site/data/
.venv/bin/python -m unittest discover -s tests -v        # tests (fixtures never reach build/ or site/)
.venv/bin/python pipeline/queries.py                     # summary queries in queries/
.venv/bin/python tools/check_links.py                    # check every source URL still answers
.venv/bin/python tools/fetch_boundaries.py               # refresh NYS civil boundaries (only when the state republishes)
```

Open the map (it needs a local web server, not a file:// path):

```bash
python3 -m http.server 8765 -d site
```

Then go to http://localhost:8765.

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
- `data/verified/`: hand-checked facts with citations (YAML), import rules, and `site.yaml` (records hidden from the map, kept in the database).
- `data/export/`: every table as CSV, written by the build. `data/ledger.csv`: every record ID ever loaded.
- `eval/`: the Session 2 model comparison: 15 documents, scorer, reference key, runs and results.
- `prompts/`: role prompts and the shared input/output contract.
- `queries/`: summary SQL. `pipeline/queries.py` runs it.
- `site/`: the map (plain HTML, CSS and JavaScript, no libraries). `site/data/` is generated by the build.
- `data/boundaries/`: NYS civil boundaries, simplified, with `meta.json` (publication date, retrieval date, use limitation).
- `tools/`: Legistar scripts, boundary download, link checker, document text extraction.
- `data/snapshots/`: small public data snapshots, dated. Raw downloads go in `data/raw/`, which is not committed.
- `docs/run-log.md`: factual run log kept by Claude.
- `docs/journal-notes.md`: draft notes for Hayden's own journal entries.

## Journal

Dated entries below are written by Hayden.
