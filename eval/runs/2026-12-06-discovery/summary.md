# Discovery run: Chemung County, 2026-12-06

Searches and fetches logged: 34 (3 Legistar attempts, 5 web searches, 26 curl fetches of robots.txt, pages and PDFs). The run stopped under the 40 budget.

Useful official sources: 2 rated yes (the Open Book snapshot, which was given at the start, and gis.ny.gov/orthoimagery) plus 12 rated partial (the county GIS page, budget index, Legislature page, Purchasing page and eight budget PDFs). Yield: 2 yes per 34 searches (0.06), or 0.04 if the given Open Book snapshot is not counted. Counting partial sources it is 14 per 34 (0.41), but 8 of those are scanned budgets that could not be searched.

What was found. Open Book lists three Chemung agreements with ITS (X000549 in 2018, X000736 in 2023, X000940 in 2026). The state program page (gis.ny.gov) shows Chemung flown in 2018, 2022 and 2025, which lines up with all three. No record of EagleView, Pictometry, planimetric, change detection or lidar purchases was found anywhere.

Blocked: chemungcony.portal.civicclerk.com (CivicClerk) disallows ClaudeBot and GPTBot in robots.txt, so the legislature's agendas, minutes and resolutions on that portal were not read. One process error: before I read the CivicClerk API host's own robots.txt, I made two requests to it (one returned event metadata, one a 404). I used nothing from them and made no further requests. The county site (chemungcountyny.gov) and the City of Elmira site list ClaudeBot only with path disallows (/bids.aspx, /search and similar), not a site-wide block, so I used them and avoided those paths.

Could not reach or use:
- Legistar: no Chemung client exists under chemungcounty, chemung or elmira.
- The county's bid listings (/bids.aspx) are disallowed for AI agents.
- The county budget PDFs for 2016 to 2023 are scanned images with no text layer (the 2021 one is also encrypted), so keyword search found nothing. That says nothing about whether imagery lines exist.
- Budgets after 2023, Town and City of Elmira council minutes, and the Real Property Tax Services property viewer (chemung.sdgnys.com) were not fetched.

Three most promising next sources:
1. The CivicClerk portal, which is the likely home of 2022-onward resolutions that authorize the ITS agreements. It is blocked for automated reading, so a person would have to read it in a browser.
2. The county budgets (DocumentCenter 1234, 1245, 1246, 1247, 1248, 11023, 11024), read page by page or OCRed for Planning and Real Property Tax Services lines. The 2018 to 2019 and 2023 to 2024 budgets are the first to check, as they follow the agreements.
3. Elmira and Chemung County council minutes and the county's bids page for any oblique imagery purchase outside the state program (Elmira city council on Granicus, bids.aspx read by a person).
