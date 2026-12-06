# Pilot scope

Search date: 2026-12-06. Every choice here is a reversible default; change it in this file and say why in the run log.

## Jurisdictions

- County: Albany County.
- Municipality 1: City of Albany.
- Municipality 2: Town of Bethlehem.

### Why these

1. Albany County publishes its legislature through Legistar, and the Legistar Web API answers without a key (`webapi.legistar.com/v1/albanycounty`). Every resolution comes with its request-for-legislative-action form, cover letter and attached agreement. That gave a full planning-to-contract trail for the 2024 imagery upgrade in one afternoon.
2. The county's own record names both municipalities as buyers. Resolution 80 of 2021 says the Town of Bethlehem and the City of Albany "seek to contribute funds in amounts up to $9,700 and $5,950, respectively". Resolution 56 of 2017 did the same. So the two municipalities are picked because public records show them paying for imagery, and for no other reason.
3. One city and one town. The city has its own assessor and Common Council; the town has a town board. Both sit inside the 2024 upgrade area (the ITS agreement lists Albany and Bethlehem among the municipalities upgraded to 0.5 ft).
4. Albany County was flown in the state program in 2021 and 2024 (gis.ny.gov/orthoimagery), so there are two recent cycles to compare.

Weakness: the City of Albany and Bethlehem both publish on CivicPlus (Agenda Center, Document Center). The plan asked for different publishing systems. The county (Legistar) differs from both, but the two municipalities do not differ from each other. Swap one for a municipality on another system in Session 2 if this matters; Colonie and Guilderland are also in the 2024 upgrade area and have not been checked.

### Considered and set aside

- Ulster County. Its legislature site (legislature.ulstercountyny.gov) blocks ClaudeBot, Claude-SearchBot, anthropic-ai, GPTBot and ChatGPT-User in robots.txt. That reads as a refusal of AI agents, so it is out for automated research. Open Book still shows Ulster's ITS upgrade contract X000706 ($76,829.14, 2022). Ulster records can be read by a person in a browser.
- Dutchess County. robots.txt allows access; not researched yet.

### Still to investigate

Every other county. The Open Book list of ITS revenue contracts (data/snapshots/openbook-its-revenue-contracts-2026-12-06.csv) has 17 orthoimagery agreements over $25,000 from 10 counties and New York City (2016 to 2026). Those are the next candidates.

## How county imagery is bought (what Session 1 found)

- The state's Statewide Digital Orthoimagery Program, run by ITS Geospatial Services, flies about a quarter of the state each year at 1.0 ft four-band resolution at no cost to localities. ITS buys this from a vendor: The Sanborn Map Company under ITS contract C000567 (2020-01-10 to 2027-01-09, $7,580,000 current amount, $7,576,195.10 spent to date per Open Book). A new Sanborn contract, C000835 ($6,500,000, 2026-03-16 to 2031-09-15), covers the next cycle. Before Sanborn, Axis Geospatial held C300036 (2014 to 2020).
- Counties and cities that want more pay ITS for "upgrades" (0.5 ft or finer, other imagery types). They sign an agreement with ITS; ITS exercises the option on its vendor contract. When the agreement is over $25,000 the Comptroller approves it and it appears in Open Book as an ITS "Revenue Generating" contract with the county as the "vendor".
- So for imagery under the state program, the county's money goes to ITS, not to a vendor, and the county's contract is with the state. The vendor relationship is ITS to Sanborn.
- Not yet checked: county purchases outside the state program (EagleView/Pictometry oblique imagery for assessors, change detection). No Albany County Legistar matter title names Pictometry, EagleView, planimetric, change detection or lidar (the earliest matters seen in the API date from 2020; the full start date is unchecked). That does not rule them out: smaller purchases may never reach the legislature.

## Date range

2016-01-01 to the search date. Covers three state cycles for Albany County (2017 per Resolution 56 of 2017; 2021 and 2024 per gis.ny.gov) and the Open Book records back to 2016.

## Imagery vocabulary

Include: aerial imagery, aerial photography, orthoimagery, orthophotography, digital orthoimagery, ortho upgrade, oblique imagery, Pictometry, EagleView, planimetric mapping, change detection (assessor), imagery acquisition, imagery processing.

Track separately: lidar, elevation, topographic survey, when scope or pricing is separate.

## Exclusions

- Satellite imagery subscriptions bought as part of unrelated software (for example inside a CAD or 911 system) unless the record prices the imagery.
- Drone programs for inspections (bridges, roofs) unless they produce mapping deliverables.
- "Imagery" in unrelated senses (murals, body cameras). See the dead end in registry/searches.csv.
- Federal records unless a New York buyer or New York area is documented.
