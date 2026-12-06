# Data dictionary

Schema version 1. Full definitions and constraints: [schema/schema.sql](../schema/schema.sql).

## Where rows come from

| Input (committed) | Becomes |
|---|---|
| `registry/sources.csv` | `source_documents`, `retrievals` |
| `registry/searches.csv`, `registry/leads.csv` | `searches`, `leads` |
| `data/verified/reference.yaml` | `jurisdictions`, `organizations`, `org_aliases`, `coverage` |
| `data/verified/<county>.yaml` | curated `projects`, `project_service_areas`, `events`, `event_parties`, `evidence` |
| `data/verified/imports.yaml` + `data/snapshots/openbook-*.csv` | imported `projects` and `events` (one event per Open Book row) |

## Tables

- `jurisdictions`: places. `kind` is state, county, city, town, village or nyc_borough. A village has `contained_in_id` set to its town, so a village purchase also falls inside the town.
- `organizations`: governments, state agencies, vendors. Open Book names map through `org_aliases`; unknown county names create a county and its government on import.
- `source_documents`: every document or dataset checked, with URL, date checked, robots.txt finding and a 16-character SHA-256 prefix of the file.
- `projects`: one purchase followed across documents. `buyer_org_id` is who pays. `origin` is `curated` (hand-checked YAML) or `import` (Open Book row).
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

## Rules the build enforces

- A `paid` event must have `amount_type = payment`, and `payment` only appears on `paid` events.
- Every verified event cites at least one registered source.
- Quoted passages are checked against the local text of the source when one exists in `eval/sources/`. A passage that is not found stops the build.
- Event, project and source IDs are unique; a duplicate entry stops the build.
- A contract carried by a curated project is skipped on import, so it is counted once.
