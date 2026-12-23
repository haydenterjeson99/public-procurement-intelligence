# Worcester, MA discovery (2026-12-23)

40 lines in searches.jsonl (searches, fetches, refusals and robots.txt reads): the limit. 23 sources in sources.jsonl (1 yes, 10 partial, 12 no). No scans, no OCR.

Page numbers are PDF page numbers in the saved file. PDF text for searching is in the matching `.pdf.layout.txt`.

## Found

- FY26 adopted operating budget, raw/62609548b9eab4aa.pdf, PDF p.373 (Assessing Division): ordinary maintenance down $35,500, "associated with the transfer of funds to the Department of Innovation and Technology for Adobe licenses, NearMap software, telephones, and IT hardware supplies." This shows Nearmap was paid from the Assessing budget and moved to Innovation and Technology in FY26. It gives no Nearmap amount; $35,500 is a net change covering several items.
- Same book, PDF p.375: Assessing software $91,000 (FY25), $75,000 (FY26). No vendor named.
- FY25 operating budget, raw/97550f49983d7bac.pdf, PDF p.298: Assessing software $91,000 recommended; the FY24 column is blank ($ -). No vendor named.
- FY27 proposed operating budget, raw/2f4ea152b20b2e21.pdf, PDF p.405: Assessing software $103,400 recommended. No vendor named.

These are appropriations, not payments. Nothing ties an "Assessing software" figure to Nearmap.

Five capital budgets (FY21, FY23, FY25, FY26, FY27 proposed) and the FY22 and FY23 operating budgets have no imagery or vendor match.

## Unverified leads (third-party pages, seen in search results only, not fetched)

- A govly.com signal, "December 1, 2026 Regular City Council Meeting", which the search tool summarized as including a $27,250 annual Nearmap payment. The city journal was unreadable, so neither the item nor the city is confirmed.
- An rfpmart.com listing: Worcester "Aerial Imaging and Assessing Services", due 2021-06-23, oblique and overhead views, historical ortho 2018 to 2020. No bid number or award seen.
- The Worcester Atlas (experience.arcgis.com) is described in search results as offering a 2026 Nearmap basemap.

## Blocked or failed

- services1.arcgis.com (Open Checkbook data): robots.txt 403, treated as a refusal. The portal's own download endpoint was not tried, because it serves the same data.
- worcesterma.primegov.com (council records): robots.txt disallows Claude agents. www.worcesterma.gov/city-clerk/public-agency-meetings redirects there. Copies of its agendas on other sites were not fetched.
- www12.worcesterma.gov and new.worcesterma.gov (council agendas and journals): robots.txt timed out.
- www.worcesterma.gov/finance/budget: 404.
- COMMBUYS and mass.gov were not fetched.

## Three best next sources

1. Open Checkbook on opendata.worcesterma.gov (historical 2015 to June 2023, FY24 to FY27): a person downloads the files and filters for Nearmap, Pictometry, EagleView, Insight, SHI and Sanborn. This would give actual payments.
2. City Council journal or agenda for 2026-12-01 (and the 2021 meetings), opened by a person, or retried later if www12.worcesterma.gov answers.
3. COMMBUYS: the 2021 aerial imaging bid and any Nearmap purchase order (buyer City of Worcester). Also the FY24 operating budget and FY22 Assessing pages for the software line that paid before FY25.
