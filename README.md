# Public procurement intelligence

What Northeast public agencies buy in geospatial imagery, from whom, for how much, and what they plan to buy next. Every number links to the public record it came from.

The database is the product; the map is a view of it. Where to read the database and how it is set up: [DATABASE.md](DATABASE.md).

The plan is in [docs/plan.md](docs/plan.md) (copied from the Google Doc "Public Procurement Intelligence", 1W_ZP1dyASiOkY94RYN0yAe1TJVTjGMA42qzOFvkgtso).

## Status

- Session 1 (trace one procurement, build the source registry): done, waiting for review. Pilot: Albany County, City of Albany, Town of Bethlehem. First trace: [Albany County's 2024 orthoimagery upgrade](docs/trace-albany-county-2024-ortho-upgrade.md).
- Session 2, pipeline half: schema, loader and tests done. It started with 37 verified events from Albany County, Warren County and Open Book.
- Session 2, role comparison: done, waiting for review. A single Sonnet pass and the four-role pipeline (Haiku extraction, Opus verification, Sonnet integration) both found all 33 reference amounts on 15 documents with no unsupported claims. Opus verification got every stage and buyer right; the single pass missed 4 stages for a third of the tokens. Results: [eval/results/2026-12-06.md](eval/results/2026-12-06.md).

- Session 3 (the map): done, waiting for review. A local map of all 62 counties, 995 cities and towns and 532 villages from NYS civil boundaries (March 2026). Pick a county to see its municipalities, with villages drawn inside their towns. Click a place for its records, kept apart by role: buyer, contributor and service area. Also separate views for awards and upcoming opportunities, summary tables, and a table alternative to the map.

- After Session 3 (2026-12-06): the NYS Contract Reporter was searched for imagery bids (none open; two Rockland County bids closed in October and November 2026). Erie County added: its 2025 RFP and the $811,668 EagleView authorization (Resolution 26 of 2026). The Session 2 pipeline was tested on these new documents: [results](eval/results/2026-12-06-new-counties.md). The map now follows Hayden's brand guide (`site/brand.css`, copied from `~/Projects/brand-guide`).

- 2026-12-06, later: side panel rebuilt, Database tab, CSV exports and a ledger so the database never loses a record ([DATABASE.md](DATABASE.md)); weekly Contract Reporter check as a GitHub Action; Discovery role tested on Chemung County ([results](eval/results/2026-12-06-discovery.md)); Vermont scoped ([docs/vermont-scope.md](docs/vermont-scope.md)).

- 2026-12-06 and 2026-12-07: research loop ([docs/research-loop.md](docs/research-loop.md)). Batch 1 covered St. Lawrence, Greene, Schuyler and Cortland; batch 2 covered Saratoga, Dutchess, Monroe and Oneida.

- 2026-12-21: New York City's purchases from City Record notices; batch 3 (Steuben, Niagara, Chautauqua, Broome, Rensselaer; [review](eval/results/2026-12-21-batch3.md)); a reader for scanned PDFs (`tools/ocr.py`); a check of which county sites allow AI tools ([registry/county-sites.csv](registry/county-sites.csv)); a plan for the other northeastern states ([docs/region-plan.md](docs/region-plan.md)).

- 2026-12-22: the database and map now hold more than one state. Connecticut added: its nine planning regions, 149 towns, 20 cities and 10 boroughs, the statewide imagery contract with its 11 payments, and purchases by MetroCOG and the Town of Greenwich. Batch 4 also searched Putnam, Oswego, Jefferson, Sullivan and Wayne counties ([review](eval/results/2026-12-22-batch4.md)).

- 2026-12-23: Massachusetts added: 14 counties, 351 cities and towns, the state's 2023 and 2025 flights with $1,223,184.65 in payments, and the 2027 flight. Batch 5 also searched Livingston, Orleans, Wyoming, Cattaraugus and Madison counties, three Connecticut places and three Massachusetts ones ([review](eval/results/2026-12-23-batch5.md)). The weekly bid check now covers Connecticut's bid board.

- 2026-12-23, later: New Jersey added: 21 counties, 564 municipalities, the 2020 and 2025 statewide flights (no price found) and purchases by Bergen, Monmouth and Ocean counties. Batch 6 also searched five more New York counties and three Massachusetts cities, and reopened Orleans and Oswego after a bug in the fetch tool was fixed ([review](eval/results/2026-12-23-batch6.md)). The weekly bid check now covers COMMBUYS, the Massachusetts bid site.

- 2026-12-23, evening: Vermont added: 14 counties, 252 cities and towns, 30 villages, 4 gores, and the state's aerial photo and lidar programs with 39 payments ($2,865,422.94). Batch 7 also searched Burlington, Hunterdon, Cape May and Essex counties in New Jersey and Tioga, Essex, Franklin, Lewis and Schoharie counties in New York ([review](eval/results/2026-12-23-batch7.md)). The weekly bid check now covers NJSTART, the New Jersey bid site.

- 2026-12-29: Pennsylvania added: 67 counties and their 2,571 boroughs, cities, towns, townships and home rule municipalities, the state emergency agency's photo program and two regional purchases around Philadelphia (no prices found). Batch 8 also added Gloucester County, New Jersey and Greater Bridgeport's December 22 vote, and searched seven more counties ([review](eval/results/2026-12-23-batch8.md)). To carry on the research in Claude Code, run `/keep-searching`; where it stands is in [docs/next.md](docs/next.md).

- 2026-12-29, later: Batch 9 added nine purchases by five Pennsylvania counties that buy on their own: Adams, Blair, Carbon, Elk and Greene. The first prices and payment records in that state are among them ([review](eval/results/2026-12-29-batch9.md)).

- 2026-12-29, evening: Batch 10 added eight purchases: four Pictometry contracts by Philadelphia, two flights by Perry County and one by Delaware County, Pennsylvania, and the Nearmap subscription of Hudson County, New Jersey ([review](eval/results/2026-12-29-batch10.md)). Berks County uses both companies' photos, with no price found.

Now: 103 purchases by 57 buyers (55 by 28 in New York, 9 by 5 in Connecticut, 8 by 4 in Massachusetts, 8 by 8 in New Jersey, 4 by the state of Vermont, 19 by 11 in Pennsylvania, each state included), 306 recorded steps, 221 source documents and 78 open leads. Live map: https://public-procurement-intelligence.pages.dev (Cloudflare Pages, free plan; see [docs/publishing.md](docs/publishing.md)). Proposed, not built: county bid pages, three more northeastern states.

Details in [docs/run-log.md](docs/run-log.md).

## Coverage

Reviewed in part in New York: 39 counties (Albany, Warren, Erie, Rockland, Chemung, St. Lawrence, Schuyler, Cortland, Greene, Saratoga, Dutchess, Monroe, Oneida, Steuben, Niagara, Chautauqua, Broome, Rensselaer, Putnam, Jefferson, Sullivan, Wayne, Livingston, Wyoming, Cattaraugus, Madison, Orleans, Oswego, Clinton, Otsego, Herkimer, Montgomery, Delaware, Tioga, Essex, Franklin, Lewis, Schoharie, Hamilton), New York City, City of Albany and Town of Bethlehem. Delaware's own site and Montgomery's resolution pages refuse AI tools. In Connecticut: the state contract, the Greater Bridgeport, Naugatuck Valley, Southeastern and Western councils, the Town of Greenwich and the City of Norwalk. In Massachusetts: the state, Boston, Cambridge, Worcester, Springfield and Quincy. In New Jersey: the state and Bergen, Monmouth, Ocean, Burlington, Hunterdon, Cape May, Essex, Gloucester, Camden, Sussex, Cumberland and Hudson counties; Atlantic, Mercer, Middlesex, Morris, Passaic, Salem, Somerset and Warren refuse AI tools or automated requests. In Vermont: the state only. In Pennsylvania: the state, the regional planning commission, Philadelphia, and Adams, Berks, Blair, Bucks, Carbon, Chester, Delaware, Elk, Greene, Lancaster and Perry counties; Montgomery and Westmoreland refuse AI tools. The gaps for each one are in [data/export/coverage.csv](data/export/coverage.csv). Every other place is labeled "Not reviewed" on the map.

Statewide: Open Book (ITS revenue agreements over $25,000 and the named vendors) and the NYS Contract Reporter (open ads and the closed ads it still lists). Upgrades of $25,000 or less are not in Open Book, so they turn up only in county records, as Chautauqua's did.

Of 41 county sites checked on 2026-12-21, 26 allow AI tools and 13 refuse. The other two, Onondaga and Fulton, could not be reached from this Mac until 2026-12-29; both allow AI tools. Ulster, Westchester, Suffolk and Nassau also refuse. Those counties need a person to read their pages.

Payments are rare outside the state ledgers. Connecticut, Massachusetts and Vermont publish single payments, and so does the City of Springfield. New Jersey publishes yearly totals by agency and company, and none is tied to imagery. New York shows the state's running totals to Sanborn on C000567 and C000835. Two counties print spending: Dutchess on one project, Madison on a budget account named Pictometry. In Pennsylvania, Philadelphia publishes payments to date on its contracts, and the budgets of Carbon and Perry counties print yearly spending on photo lines. Approvals to pay, such as Steuben's, are recorded as approvals.

## Setup and refresh

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
brew install tesseract poppler                           # only for scanned or locked PDFs
.venv/bin/python pipeline/build.py                       # rebuild the warehouse, Parquet exports and site/data/
sh tools/run_tests.sh                                    # tests, five at a time (fixtures never reach build/ or site/)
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
