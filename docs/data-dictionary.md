# Data dictionary

Schema version 3 (adds a `state` column and the place kinds planning region and borough). Full definitions and constraints: [schema/schema.sql](../schema/schema.sql).

## Where rows come from

| Input (committed) | Becomes |
|---|---|
| `registry/sources.csv` | `source_documents`, `retrievals` |
| `registry/searches.csv`, `registry/leads.csv` | `searches`, `leads` |
| `pipeline/states.yaml` | which states exist, which are live, their place levels and page text |
| `data/boundaries/*.geojson` (NYS civil boundaries, March 2026) | all 1,589 New York `jurisdictions` below the state, and `jurisdiction_within` |
| `data/boundaries/ct/*.geojson` (Census Bureau, ACS 2025) | 188 Connecticut `jurisdictions` below the state, and `jurisdiction_within` |
| `data/verified/reference.yaml` | names and notes for curated `jurisdictions` (checked against the boundaries), `organizations`, `org_aliases`, `coverage` |
| `data/verified/<county>.yaml` | curated `projects`, `project_service_areas`, `events`, `event_parties`, `evidence` |
| `data/verified/imports.yaml` + `data/snapshots/openbook-*.csv` | imported `projects` and `events` (one event per Open Book row) |
| `data/verified/imports.yaml` + `data/snapshots/openbook-results-*.html` | `paid` events: the state's cumulative "Spending to Date" on its vendor contracts |
| `data/verified/imports.yaml` (`ledger_payments`) + `data/snapshots/ct-ledger-*.json` | `paid` events: one per payment in Connecticut's ledger, tied by contract number |

## Tables

- `jurisdictions`: places, from NYS civil boundaries and, for other states, Census boundaries. `kind` is state, county, planning_region, city, town, village or borough (New York City's five boroughs are loaded as counties). In Connecticut the planning region takes the county's place in `county_id`; a town that shares its limits with a city or borough is listed once, as the city or borough. `state` is ny or ct, and is also on `source_documents`, `leads`, `contracts`, `comparable_prices` and `open_solicitations`; a purchase belongs to its buyer's state (view `project_states`). IDs are `ny-<kind>-<name>`; the ten town names used in more than one county get the county appended (`ny-town-franklin-delaware`). `contained_in_id` is a village's first town. `boundary_source` names the layer and SWIS code; `boundary_vintage` gives the publication and retrieval dates.
- `jurisdiction_within`: every town and county a place lies in. 76 villages span two or more towns, and a few villages and cities span counties, so use this table (not `contained_in_id`) for drilldown.
- `organizations`: governments, state agencies, vendors. Open Book names map through `org_aliases`; unknown county names create a county and its government on import.
- `source_documents`: every document or dataset checked, with URL, date checked, robots.txt finding and a 16-character SHA-256 prefix of the file.
- `projects`: one purchase followed across documents. `product_category` adds `orthoimagery_and_oblique` (schema v2). `buyer_org_id` is who pays. `origin` is `curated` (hand-checked YAML) or `import` (Open Book row).
- `project_service_areas`: where the work covers, kept apart from the buyer. `coverage` is full, partial or unknown.
- `events`: one procurement step. `stage` is planned, budgeted, solicited, approved, awarded, contracted, amended, paid or delivered. `amount_type` says what the number is (estimate, appropriation, budget_amendment, authorization_ceiling, contract_amount, amendment, payment, contribution_ceiling, other). `link` is `documented` when a source ties the event to its project, `inferred` when only dates or context do.
- `event_parties`: who did what in an event (buyer, seller, vendor, contributor, approver).
- `evidence`: one citation per supported field, with the exact passage. Every verified event has at least one.
- `candidates`: facts proposed by the extraction role, not yet verified. Empty until the Session 2 role runs.
- `coverage`: what was searched per jurisdiction and source type, and what is missing.

## Views

- `contracts`: each contract once (keyed on contract number and project), with original amount and amendments summed separately.
- `comparable_prices`: unit prices, only where a source documents the survey area. Empty today.
- `open_solicitations`: solicitations whose documented deadline has not passed on the day you query.

## Summary queries

`queries/*.sql`, run with `.venv/bin/python pipeline/queries.py`: awards by buyer, by seller or vendor, by product, comparable unit prices and upcoming deadlines. Award queries read the `contracts` view, so each contract counts once. Every query groups by state, and nothing adds amounts across states. Groups under 5 contracts are labeled "small sample".

## Map data

`pipeline/site_data.py` (run by the build) writes `site/data/records.json` (places with coverage labels and next source to check, projects with events, evidence and source links, summaries) `site/data/region.json` (state outlines for the opening map) and `site/data/boundaries/<state>.json` (one simplified shape per place, keyed by jurisdiction ID, loaded when the state is opened). A place with no coverage rows is labeled "Not reviewed"; counties add "statewide Open Book list only", because the statewide Open Book search covers agreements over $25,000 in every county.

## Rules the build enforces

- A `paid` event must have `amount_type = payment`, and `payment` only appears on `paid` events.
- Every verified event cites at least one registered source.
- Every curated jurisdiction must exist in the boundary files with the same kind, county and town.
- A village's town must lie in one of the village's counties. A borough lies in a town or city of its planning region.
- Every purchase's buyer must belong to a state.
- Paid events come only from payment records (Open Book Spending to Date on ITS vendor contracts, one Dutchess County report, and Connecticut's ledger, whose row count and total are checked against `imports.yaml`). County revenue agreements show $0.00 spent because money flows to the state, so they get no paid event.
- Quoted passages are checked against the local text of the source when one exists in `eval/sources/` or `data/text/<source_id>.txt` (committed text excerpts of PDFs and pages kept in `data/raw/`, which is not committed). A passage that is not found stops the build.
- Event, project and source IDs are unique; a duplicate entry stops the build.
- A contract carried by a curated project is skipped on import, so it is counted once.
- The database only grows: every source, organization, project, event and lead ID ever loaded is listed in `data/ledger.csv`, and a build missing any of them stops. Hide records from the site in `data/verified/site.yaml` instead; hiding an ID that does not exist stops the export.

## Exports

Every build of the real data writes each table as CSV to `data/export/` (committed, readable on GitHub) and as Parquet to `build/export/` (not committed). See [DATABASE.md](../DATABASE.md).
