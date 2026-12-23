# Vermont: scope for a second state

Written 2026-12-06 as a plan. The state part was built on 2026-12-23 (batch 7): the map, 39 payments, the photo contract and the legislature's testimony. Towns and regional planning commissions have not been searched. What changed from the plan: boundaries come from the Census Bureau, as in the other new states, and the map opens on counties.

The two questions below were followed up. The contract is number 40938 (up to $950,000, April 2021 to March 2026). No document explains the second lidar payment of $728,547.75, so it is shown as the ledger lists it, with lead L-062.

## Why Vermont is a useful second state

It looks like New York from a distance and differs underneath, which is what tests whether the method carries over.

- Same shape: a state agency runs a statewide imagery program and local governments can pay for more. In Vermont that is VCGI (Vermont Center for Geographic Information, in the Agency of Digital Services). Its "Imagery Buy-Up Options" page is titled for exactly this ([vcgi.vermont.gov/imagery-buy-options](https://vcgi.vermont.gov/imagery-buy-options), not read: see access below).
- Different buyers: Vermont counties have almost no government. Towns, cities, villages and the regional planning commissions (RPCs) would be the local buyers, so the map's county-first drilldown has to change.
- Different records: Vermont publishes state vendor payments line by line. New York's Open Book gives only a running total on the state's own contracts.

## What was checked today

robots.txt, read 2026-12-06 with the project's user agent:

| Host | What it has | AI agents |
|---|---|---|
| vcgi.vermont.gov | Imagery program, buy-up options | Blocks ClaudeBot, anthropic-ai, Claude-Web, GPTBot site-wide |
| bgs.vermont.gov | State purchasing: bids, current contracts | Same block |
| spotlight.vermont.gov | Transparency site (links to payment data) | Same block |
| tax.vermont.gov | Property valuation and reappraisal | Same block |
| vtbuys.vermont.gov | State bid portal (VTBuys) | `Disallow: /` for every agent |
| data.vermont.gov | Open data portal (Socrata): vendor payments, contracts | Allowed, crawl delay 1 s |
| geodata.vermont.gov | State GIS data hub (boundaries) | Allowed, crawl delay 60 s |
| legislature.vermont.gov | Capital bill testimony, reports | Allowed except bill-status paths, crawl delay 30 s |

So the state's own program and purchasing pages are out for automated research, as Ulster County is in New York. The money side and the boundaries are open.

## First result: state payments to Sanborn

data.vermont.gov dataset p5kg-p2h8 ("Vermont Vendor Payments", 2,614,368 rows, quarters ending 2009-09-30 to 2026-09-30) has 14 payment rows from the Agency of Digital Services to "The Sanborn Map Company" (two spellings). Query used:

```
https://data.vermont.gov/resource/p5kg-p2h8.json?$select=qtrending,govtunit,vendor,description,account,amt&$where=vendor like 'The Sanborn Map%'&$order=qtrending
```

| Quarter ending | Description | Amount |
|---|---|---|
| 2022-03-31 | Digital Orthophoto Mapping | $42,616.20 |
| 2022-12-31 | ADS - Digital Orthophoto Map / Digital Orthophoto Mapping (3 rows) | $91,985.63 |
| 2023-09-30 | ADS-LIDAR Grant Match | $728,547.75 |
| 2024-03-31 | Digital Orthophoto Mapping / ADS - Digital Orthophoto Map (4 rows) | $211,277.68 |
| 2025-06-30 | ADS VCGI (2 rows) | $198,712.99 |
| 2026-06-30 | ADS-LIDAR Grant Match | $728,547.75 |
| 2026-09-30 | ADS VCGI (2 rows) | $185,071.11 |

These are real payments, with a quarter and a purpose line. Two things to check before loading: the lidar row repeats the same $728,547.75 three years apart (a second payment or a re-posting?), and lidar goes in its own category under the pilot rules. No state payment to EagleView, Pictometry or Nearmap appears in the same dataset.

Not yet checked: the "Purchase Orders with Vendor Information" (8ewu-igdm) and "Executed Contracts for Service" (dz5q-8uqb) datasets on the same portal, which may give the contract itself.

From search results only (not opened): a 2021 Sanborn press release announcing a five-year VCGI orthoimagery contract, and Legislature capital bill testimony on orthophotography funding (2015, 2017, 2019, 2021) at legislature.vermont.gov, which is open to automated reading.

## How the work would run

Session V1, the trace (one session):
1. Load Vermont boundaries from geodata.vermont.gov (towns, cities, villages, gores and unorganized towns; record the vintage). Census TIGER is the fallback.
2. Trace the state program: capital bill testimony (funding requested), the Sanborn payments above, and the contract record from the open data portal if it is there.
3. Find buy-ups: which towns or RPCs paid VCGI for sharper imagery or lidar. VCGI's own buy-up page is blocked, so look for the payments going the other way (town payments to the state) and for town reports and selectboard minutes on town sites (robots.txt checked per town).
4. Pick one RPC and two towns with different publishing systems, as Albany, Bethlehem and the City of Albany were picked in New York.

Session V2, the pipeline:
- A Vermont payments importer (Socrata API, saved as dated snapshots), the counterpart of the Open Book importer.
- Code changes so a second state fits: a state config file (state code, boundary source, ID prefix `vt-`, data sources), place kinds `gore` and `unorganized_town` in the schema, and the map's projection, which is fixed to New York today (`site/app.js`, LAT0 and offsets).
- The ledger and CSV exports carry over unchanged.

Session V3, the map: a state switcher, Vermont drawn with towns as the first level (counties only as outlines).

## Decisions for Hayden

1. The blocked state pages (VCGI buy-up page, BGS contracts, VTBuys bids): leave them out, or read them by hand in a browser and log them, as was done for Rockland in New York.
2. Whether Vermont starts now or after more New York counties. The plan says finish New York coverage first; Vermont's open payment data makes it a cheap test of the second-state code changes.
