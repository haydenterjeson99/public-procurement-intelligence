# Northeast expansion: plan

Written 2026-12-21. Hayden approved stages 1 and 2 on 2026-12-22 and stages 3 to 5 on 2026-12-23. He approved publishing Pennsylvania (stage 6) on 2026-12-29. The site opens on the region, and Connecticut, Massachusetts, New Jersey, Vermont and Pennsylvania are live. Stage 7 waits for approval.

## The short version

Start with Connecticut, then Massachusetts, New Jersey, Vermont and Pennsylvania. Rhode Island, New Hampshire and Maine come last because their state sites mostly refuse automated reading.

The order follows one finding: the first three states publish line-by-line or yearly payments to named vendors, for free, through the same kind of data service (Socrata). One importer can read all three, plus Vermont. In New York most of the work is reading county minutes; in these states the first records come from a query.

## What was tested on 2026-12-21

Each host's robots.txt was read with the project's fetch tool, then the payment data was searched for imagery vendors. Everything is saved in `eval/runs/2026-12-21-region/`.

| State | Payment data | What the test found | Blocked |
|---|---|---|---|
| Connecticut | data.ct.gov, state ledger, single payments with contract number and purpose | 11 payments to Dewberry on contract 23OPM0266AA, $4,984,983.86 from 2023-05-12 to 2026-11-04, coded "ARPA-Statewide GIS Capacity" and "Surveying & Mapping" | None of the hosts needed |
| Massachusetts | cthru.data.socrata.com, state spending, single payments | Technology office (EOTSS) paid NV5 Geospatial $1,223,184.65 and Sanborn $342,999.33, budget years 2023 to 2026 | www.mass.gov (MassGIS pages) |
| New Jersey | data.nj.gov, yearly totals by agency and vendor, 2004 to 2026 | Pictometry $174,791 from Law and Public Safety in 2008; Dewberry $6,503,202 and $6,007,985 from Environmental Protection in 2013 and 2014, purpose not stated | None of the hosts needed |
| Vermont | data.vermont.gov, single payments | 14 payments to Sanborn, 2022 to 2026 (see `vermont-scope.md`) | Program, purchasing and bid pages |
| Pennsylvania | Treasury contract library (patreasury.gov) | Allowed by robots.txt; not searched yet. A search result quotes the state's FAQ: $5.3 million to Quantum Spatial from 2018 | None of the hosts needed |
| Maine | opencheckbook.maine.gov | Allowed; not searched yet | www.maine.gov (imagery program and purchasing pages) |
| Rhode Island | none open | Purchasing site (ridop.ri.gov) and map data site are allowed | Transparency site and open data site |
| New Hampshire | none open | Only the university map data sites are allowed | Purchasing and transparency sites |

Limits of these numbers: a payment to an imagery company is not proof the money bought imagery. Dewberry is also an engineering firm (Massachusetts DOT pays it millions a year for other work). A payment is loaded only when the contract number, account or description ties it to imagery. New Jersey's yearly totals carry no contract number, so they start as leads.

## How each state buys

The local buyers differ, which decides what the map shows when someone clicks a state.

- Connecticut: counties have no government. The state runs one flight for everyone (spring 2023 and spring 2026, Dewberry), and towns or regional councils of governments can buy extras. Map levels: state, planning region, town.
- Massachusetts: a state program, paid from several agencies' accounts. NV5 Geospatial's payments line up with the spring 2023 and spring 2025 flights by company, account and month; no document found prints a contract reference beside a flight, so those ties are marked as inferred. Sanborn's payments and two to NV5 from the environmental agency are leads. NV5 was named apparent successful bidder for the spring 2027 flight (RFQ-27-04833) on 2026-07-20. Map levels: state, county (for grouping only), town.
- New Jersey: five state agencies paid for the 2020 flight and the US Geological Survey hired Quantum Spatial, so no state award or price turned up. NV5 Geospatial presented the newest statewide project in March 2026; the tie to the 2025 photos is inferred. A bid notice quoted here earlier (a five-year program with first flights in spring 2026) could not be tied to New Jersey and was removed. Counties are real governments with their own purchasing. Map levels: state, county, municipality.
- Vermont: the state map office hired one company at a time to photograph the state in parts, a fifth a year in the 2016 to 2020 plan: Quantum Spatial (now NV5 Geospatial) to 2021, then Sanborn. The legislature set aside $125,000 for each of fiscal 2018, 2019, 2022 and 2023; the 2020 and 2021 request was the same. Counties have little government, so the local buyers are probably towns and regional planning commissions. Map levels: state, county (for grouping only), town, with villages inside towns. More in `vermont-scope.md`.
- Pennsylvania: the closest match to New York. A state program plus 67 counties that buy their own (a search result names Greene County with EagleView; Perry County ran an [aerial photography RFP](https://perryco.org/wp-content/uploads/2024/10/aerial-photography-rfp.pdf) in 2024). Most county research of any state here, so it comes after the cheap ones.

## Changes to the database and map

1. Boundaries. Use the Census Bureau's cartographic boundary files for the new states: one free, public domain source with one format for all of them. New York keeps its state boundary files, which include villages inside towns.
2. A settings file per state: name, code, place levels, boundary source, payment source, the state imagery program and its seller.
3. Place IDs. New York's IDs already start with `ny-`, so nothing is renamed. New ones start `ct-`, `ma-` and so on. The database gains a `state` column and three place kinds: planning region, borough and township.
4. One payments importer for the Socrata states, saving a dated copy of every query result, as the Open Book importer does.
5. The map opens on the region. Click a state to see its places, then a place to see its records. Each state's shapes load only when it is opened: New York alone is 1.8 MB, so loading nine states at once would be slow on a phone.
6. Tables and totals get a state filter. Totals are never added across states until the same purchase types are covered in each.
7. The weekly bid check gains one state bid site at a time, after its rules are read. Connecticut's, Massachusetts's and New Jersey's bid sites all allow automated reading.

## Stages

Each stage ends with a working site and a stop for review.

| Stage | Work | Done when |
|---|---|---|
| 1. Region-ready | Settings file, place kinds, projection, state picker, tests. New York only | New York looks and counts exactly as before |
| 2. Connecticut | Boundaries, payments importer, the Dewberry contract from bid to payment, first three towns or councils | Every loaded payment matches the state ledger; map live |
| 3. Massachusetts (built 2026-12-23) | Same importer, NV5 contracts, the 2027 flight request, Boston and Cambridge | Same |
| 4. New Jersey (map, state and 12 of 21 counties built by 2026-12-29; 8 refuse access, Union not searched) | Yearly totals as leads, the statewide program award, first batch of counties | Same |
| 5. Vermont (map, payments and testimony built 2026-12-23; towns not searched) | Payments already found, boundaries, legislature testimony | Same |
| 6. Pennsylvania (map, state program and first counties built 2026-12-29) | County batches: five counties with their own purchases loaded in batch 9 (Adams, Blair, Carbon, Elk, Greene); Philadelphia, Perry and Delaware in batch 10. The Treasury contract library has a robot check, so it is not used | Same |
| 7. The rest | Maine's checkbook; what little Rhode Island and New Hampshire allow | Gaps labeled on the map |

New York keeps going alongside: one county batch between stages, from `registry/queue.csv`.

## Cost

No money: every source, the hosting and the weekly checks are free. The cost is Claude usage. Batch 3 used roughly 120,000 to 145,000 tokens for each county's search. Loading a state's payment ledger takes far less than one county, because it is a query.

## Risks

- Blocked state pages (Massachusetts, Maine, Vermont, New Hampshire). They stay marked as gaps unless Hayden reads them by hand in a browser, as was done for Rockland.
- Comparing states. Connecticut's figure covers imagery, elevation and buildings for the whole state; a New York county upgrade covers sharper imagery for one county. Unit prices are shown only when a record states both price and area.
- Vendor names change: Quantum Spatial became NV5 Geospatial, and Pictometry became EagleView. The vendor list needs these links, each with a source.
