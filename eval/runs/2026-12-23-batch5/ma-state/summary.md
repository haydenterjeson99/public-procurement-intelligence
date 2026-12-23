# Massachusetts (MassGIS, EOTSS): discovery, 2026-12-23

16 web searches logged, 31 fetch attempts, 5 blocked. 19 sources in sources.jsonl. No page numbers for HTML, JSON and Word files; section names given instead.

## Contract references (totals are sums of CTHRU rows, eval/runs/2026-12-23-batch5/ma-state/raw/25584fba8d428855.json)

None of the references appears in any document found. Every tie below rests on date, department and funding accounts.

| Reference | Paid (rows) | Closest document | Strength |
|---|---|---|---|
| 2023NV5GEOSPATIAL661 | $553,712.55, June 2023 to May 2024; E911 fund and federal highway aid | 2023 imagery metadata: spring 2023 statewide ortho, funded by MassDOT, State 911 and EOTSS (eval/runs/2026-12-23-batch5/ma-state/raw/968e4a0a51353513.json, description) | Product likely; vendor not named in that document |
| 2025NV5GEOSPATIA3361 | $669,472.10, May 2025 to July 2026; E911, highway aid, IT accounts | 2025 imagery metadata: spring 2025, 15 cm, 7.5 cm Cape Cod (eval/runs/2026-12-23-batch5/ma-state/raw/92ba762585181aef.json, description) | Product likely; vendor and funders not in that text |
| NV5GEOSPATIALBWR2025 | $49,075.38, two rows 2025-08-25; MassDEP, engineering and scientific services | none | unknown |
| NV5GEOSPATIALBWR2026 | $49,045.12, 2026-07-29; same account | none | unknown |
| 2025SANDBORNMAP00495 | $55,775.00, Oct 2024 to Jan 2025; EOTSS computer and IT accounts | none | unknown; may be GIS software or services through AppGeo, a Sanborn subsidiary since 2022 (vendor news seen in search results only; page not fetched) |
| 2026THESANBORNCO4257 | $287,224.33, Jan to Aug 2026; climate adaptation infrastructure account | none | unknown |

mass.gov search snippets name NV5 as the 2023 and 2025 imagery vendor. mass.gov refuses AI agents, so the pages were not fetched and the snippets should not be cited. A person can confirm at mass.gov/info-details/massgis-data-2023-aerial-imagery and -2025-aerial-imagery.

Statewide contract: ITS81 Category 4 (GIS), PO-24-1080-OSD03-SRC3-33007, lists both NV5 and Sanborn (eval/runs/2026-12-23-batch5/ma-state/raw/1456d57d1ea69166.sdo). ITS81 began July 2024, so it cannot be the vehicle for the 2023 NV5 reference.

## RFQ-27-04833

- Issuer: EOTSS (MassGIS). Contact Nelson Wong. Bid BD-26-1060-ITD00-ITD00-128836, alternate ID PCR-27-04833.
- Issued 2026-04-30; responses due 2026-05-28 3:00 PM (RFQ, Event Calendar; eval/runs/2026-12-23-batch5/ma-state/raw/42215b254958b9e4.sda).
- Restricted to ITS81 Category 4 vendors. The bid header says "Open Market" and the item text says restricted.
- Scope (RFQ, Description of Services): spring 2027 statewide leaf-off 4-band 15 cm ortho, optional 7.5 cm, leaf-on, QL1 lidar if funded. Initial term 24 months. "Funding for the FY26 acquisition" from MassDOT, State 911 and MassGIS. No dollar amount.
- Status: closed. Apparent Successful Bidder Notice dated 2026-07-20 names NV5 Geospatial (eval/runs/2026-12-23-batch5/ma-state/raw/cb8e3e1d4398b290.sda). No signed contract or award amount found, and no payment should be inferred.

## Other flights and town extras

- 2019: MassGIS contracted with USGS (eval/runs/2026-12-23-batch5/ma-state/raw/10cfe8ecb1608107.json).
- 2021: spring 2021, funded by MassDOT, State 911 and EOTSS (eval/runs/2026-12-23-batch5/ma-state/raw/e919cae42705427f.json).
- Lidar: QL1 east flown spring 2021 by NV5 under a USGS contract (vendor release, eval/runs/2026-12-23-batch5/ma-state/raw/0d37a9a8c19b5ee8.html); west completed 2024 (USGS fact sheet).
- Town extras: not confirmed. The RFQ allows future purchases by Eligible Entities if funding is available. A search snippet of a blocked mass.gov page says 30 municipalities paid into a 2008/2009 Boston-area upgrade; not citable from here.
- Land cover, impervious surface: newest found are 2016 land cover and 2005 impervious. Building roofprints are updated from 2019 to 2025 imagery (eval/runs/2026-12-23-batch5/ma-state/raw/4c258840909d5351.json).

## Blocked

- https://www.businesswire.com/news/home/20220914005303/en/Sanborn-Acquires-AppGeo-Creates-Geospatial-Powerhouse: robots.txt could not be read (The read operation timed out); not fetching
- https://docs.digital.mass.gov/dataset/massgis-data-layers: robots.txt could not be read (<urlopen error [Errno 8] nodename nor servname provided, or not known>); not fet
- https://lists.openstreetmap.org/pipermail/talk-us-massachusetts/2021-January/000666.html: robots.txt returned 403; treated as a refusal
- https://www.bidnetdirect.com/massachusetts/solicitations/closed-bids/statewide/Notice-of-Intent-NOI-to-Procure-Services-from-the-US-Geological-Survey/43020196313: robots.txt disallows ClaudeBot, Claude-Web, anthropic-ai for this path
- https://archives.lib.state.ma.us/server/api/core/bitstreams/cbad1395-13c7-4939-ac11-52e3d719b545/content: redirects to https://cf003.cdn.4science.cloud/4s-assetstore-prod--slimass--library/59/67/11/596711750596623559
- www.mass.gov and budget.digital.mass.gov (robots.txt returns 403)
- gis.massgis.state.ma.us (robots.txt unreadable)
- statewidecontractuserguide CUG/Guide/ITS60: 404

Note: COMMBUYS attachments were fetched with a plain GET on the public download address. Nothing was submitted or logged in to. Line "You already have an unfinished Quote" in the saved bid page is part of the page template.

## Three best next sources

1. A person opens the mass.gov 2023 and 2025 aerial imagery pages (and "What's new @ MassGIS") in a browser.
2. COMMBUYS purchase orders behind the six references (public PO view, if the PO numbers can be found by a person using COMMBUYS search).
3. MassGIS or EEA material on 2000-7080 climate work in 2026 (to learn what 2026THESANBORNCO4257 bought), and MassDEP Bureau of Water Resources on the BWR references.
