# The database

The map at https://public-procurement-intelligence.pages.dev is a view of this database. The database is the product.

## Where to look

| To see | Open |
|---|---|
| Every table as a spreadsheet-style view | [`data/export/`](data/export/): one CSV per table. GitHub shows each as a searchable table. |
| The purchases | [`data/export/projects.csv`](data/export/projects.csv) |
| Each step of each purchase, with amounts | [`data/export/events.csv`](data/export/events.csv) |
| The quoted passage behind each fact | [`data/export/evidence.csv`](data/export/evidence.csv) |
| Each contract once | [`data/export/contracts.csv`](data/export/contracts.csv) |
| Every document checked | [`registry/sources.csv`](registry/sources.csv) |
| Every search run, useful or not | [`registry/searches.csv`](registry/searches.csv) |
| Open questions | [`registry/leads.csv`](registry/leads.csv) |
| Every record ID ever loaded | [`data/ledger.csv`](data/ledger.csv) |
| Column definitions | [`docs/data-dictionary.md`](docs/data-dictionary.md) and [`schema/schema.sql`](schema/schema.sql) |

To query it yourself, clone the repo and run the build (README, "Setup and refresh"). That writes `build/warehouse.duckdb`, a DuckDB file you can query with SQL, plus Parquet copies in `build/export/`.

## How it is set up

The database is rebuilt from scratch on every run, from files committed here:

1. Hand-checked facts with quotes: `data/verified/<county>.yaml`.
2. Rules for importing state data: `data/verified/imports.yaml`, applied to dated snapshots in `data/snapshots/` (Open Book exports and pages, Connecticut's, Massachusetts's and Vermont's payment ledgers).
3. The source, search and lead registries: `registry/*.csv`.
4. Places: `data/boundaries/` (New York from the state's civil boundaries, Connecticut, Massachusetts, New Jersey and Vermont from the Census Bureau). `pipeline/states.yaml` lists the states and which are live.

`pipeline/build.py` loads these into DuckDB (`schema/schema.sql`), checks every quoted passage against the source text, and writes three things: the DuckDB file, the CSVs in `data/export/`, and the map's data in `site/data/`.

Because everything comes from committed files, the Git history is the database's history: every change to every fact has a date, a commit message and a diff.

## The database only grows

- `data/ledger.csv` lists every source, organization, purchase, event and lead ID the build has loaded, with the date it first appeared.
- If a later build is missing any of those IDs, the build stops with an error. A record can be corrected in place (its ID stays) but not deleted.
- The one exception is a merge: when two records turn out to be the same purchase (an Open Book contract and the county resolution behind it), the old ID is listed in `data/verified/merges.yaml` with its target and reason. Merges are exported to `data/export/merges.csv`.
- To take something off the website, list its ID in `data/verified/site.yaml` with a reason. It stays in every table and every CSV; the site's Database tab says how many records it is not showing.
- Snapshots in `data/snapshots/` are dated and never overwritten. A refresh adds a new file. For the state's running "Spending to Date" totals, each check date becomes its own paid event, so earlier totals stay in the database.

## Licenses

Data: CC BY 4.0 ([LICENSE-DATA.md](LICENSE-DATA.md)). Code: MIT ([LICENSE](LICENSE)).
