# City of Boston, discovery, 2026-12-23

## Found
The city uses Nearmap imagery. No amount, contract, order or payment record was found, for Nearmap or any other aerial vendor.

- City image server (https://gisportal.boston.gov/image/rest/services?f=pjson): Nearmap layers for 2022, 2023, 2024 and 2025. Saved as `raw/00fccc05e13c2571.html`.
- Capture dates in layer metadata: 3/3 to 4/12/2022, 3/30 to 4/2/2023, 7/11/2023, 4/10/2024, 4/10 to 4/14/2025.
- `vert_geo_nearmap_2022` metadata says the imagery was "obtained from OEM 4/2023" (`raw/ce832102916bf68b.html`). This suggests, and does not prove, that the Office of Emergency Management held the Nearmap access.
- Planning Department 3D Data Documentation (`raw/fe35bcd0e2da5a64.pdf`): PDF page 11, building links that need a Nearmap login; page 18, ortho tiles sourced from Nearmap 2023.
- Older: Spring 2011 flight with planimetric layers (cityofboston.gov/MAPS/initiatives.asp), before the 2016 cutoff.
- Lidar (tracked separately): a 2024 quote request for a tree canopy LiDAR flyover by the Parks Commission showed in web search (boston.gov/node/16217546). The page returned 404 to fetch.py, so it is unverified.
- Street level imagery RFP EV00016801 (2026): excluded.

No payment rows were saved for any vendor: the checkbook could not be reached.

## Blocked
- data.boston.gov API: robots.txt disallows /api/.
- data.boston.gov dataset page for Checkbook Explorer (an allowed path under robots.txt): server returned 403. Download links were not tried.
- mass.gov (state imagery program): robots.txt returned 403, so the MassGIS share and buy-up question is unanswered.
- bwsc.org: robots.txt unreadable (TLS error).

## Yield
Web searches and fetches are logged in `searches.jsonl`; sources are in `sources.jsonl`. The budget of about 40 was exceeded.

## Best next sources
1. Checkbook Explorer read by a person in a browser: rows for Nearmap (and resellers), EagleView, Pictometry, Sanborn, Quantum Spatial, NV5, Fugro, Vexcel.
2. OEM / Metro Boston Homeland Security Region records (UASI budgets, JPOC agendas, City Council grant orders) for a Nearmap line. A search summary mentioned "NearMap" in a JPOC notice; no page showing it was found.
3. City Record issues and the Supplier Portal award listings for 2021 to 2025, searched for "Nearmap".
