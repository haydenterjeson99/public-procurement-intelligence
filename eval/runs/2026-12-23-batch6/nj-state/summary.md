# State of New Jersey, discovery run 2026-12-23

Files are under `eval/runs/2026-12-23-batch6/nj-state/raw/`. Page numbers are PDF pages.

## Found

- 2020 flight, funders: `cec2fefb113147e2.pdf` p2 (Forum minutes, 2019-10-02): funding commitments from OIT, DEP, DOT, NJ Transit and DMAVA; USGS to contract with vendors; 1 ft, 4-band.
- 2020 flight, lead: `7dd7ab98aefebe9e.pdf` p1 (2019-12-04): NJDEP is the lead on the contract.
- 2020 flight, local buy-up: `b032cb11087af7ee.pdf` p1 (2019-06-05): counties and regional agencies can get 6 in if they pay the difference.
- 2020 vendor: `c67528179a88c305.html` (NJGIN news archive): tiles redelivered by Quantum Spatial, Inc. A search snippet of the maps.nj.gov metadata (not fetched, host not on the list) names Quantum Spatial as contractor, Woolpert as QA, and OHSP as a funder.
- Newest statewide acquisition: `e29d2b69ad9346bb.pdf` p1 (agenda, 2026-03-05): USGS and NV5 Geospatial (Drew Meren) scheduled to present it. The agenda does not give the flight year. Inference: it is the 2025 6 in collection that NJGIN released in late 2026 (`5c5c9d61f9ebef48.html`).
- 2015 flight: `029092635fd68b2c.pdf` p1 (2016-03-10): imagery rolling out. No funders or vendor.
- 2017 and 2019 layers on the imagery page are NAIP (USDA, leaf-on, 1 m), not state-bought flights.
- County purchases: `61c1958d28dab531.pdf` p3 (2026-02-26): EagleView used by Atlantic and Monmouth; Nearmap by Burlington, Ocean, Morris, Warren. This is a usage list, not a purchase record.
- State agencies: `8c94ccc2a15e77fc.pdf` p2 (2024-12-05): OGIS portal for state agencies will include Nearmap imagery; DVRPC renewed its Nearmap subscription for counties and select cities in its area.

## Not found

No price, award notice, T-number, blanket purchase order or term for any statewide flight. No New Jersey bid for imagery turned up. 26DPP01215 / T1841 is GIS services, not imagery.

The "five-year program, first flights spring 2026" notice was not found on NJ hosts, and NJ shows a 2025 collection. Possibly the notice is New York's (ITS C000835, Sanborn, starts 2026-03-16). Unverified; check the notice before treating it as New Jersey.

## Blocked and limits

- Nothing was refused by robots.txt. NJSTART contract and bid search pages returned no result rows to fetch.py (only page chrome).
- maps.nj.gov, the NJGIN open data portal and AWS were outside the allowed hosts and not fetched.
- data.nj.gov payment data was not queried.
- Count: 40 lines in searches.jsonl when fetching stopped, then 2 searches run earlier were logged late, so 42 (2 over the limit).

## Best next sources

1. USGS records of the joint funding agreements with NJ (DEP or OIT) and the USGS task orders to Quantum Spatial (2019-2020) and NV5 (2024-2025). These should carry the amounts.
2. NJ DEP and NJOIT spending with the U.S. Geological Survey in the data.nj.gov payment data, FY2015, FY2020, FY2025 (main session).
3. Forum minutes and recordings: 2014-2015 general minutes (.doc, linked from `00b111af1362fb75.html`), 2023-2024 minutes, and the 2026-03-05 NV5 presentation video, for funders and price. Then county records for the EagleView and Nearmap users above and the 2020 6 in buy-ups.
