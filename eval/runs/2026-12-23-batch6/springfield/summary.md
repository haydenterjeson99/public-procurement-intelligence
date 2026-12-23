# City of Springfield, MA: discovery, 2026-12-23

40 lines in searches.jsonl (web searches, fetches and robots.txt reads), at the limit. 23 sources in sources.jsonl.

## Found: city payments (Open Checkbook)
Paths are under `raw/`. These are spreadsheets, so the pointer is the Excel row on sheet 1 (no PDF pages). The `.xlsx.txt` copy holds those rows.

| Fiscal year | File | Row | What the row shows |
|---|---|---|---|
| FY2021 | 421942b6e43ebd0c.xlsx | 42595 | Sanborn Map Co, $7,640, capital account GIS20, professional services |
| FY2021 | 421942b6e43ebd0c.xlsx | 42596, 42597 | WSP USA, $8,950 and $31,500, account GIS20 |
| FY2021 | 421942b6e43ebd0c.xlsx | 2740 | Sanborn Map Co, $500, Planning (may be unrelated to imagery) |
| FY2025 | a9142a04a9435231.xlsx | 371 | Nearmap US Inc, $26,280, Board of Assessors |
| FY2026 | f5984e819a4724d7.xlsx | 348 | Nearmap US Inc, $28,645.20, Assessors, software, invoice date 2025-09-09 |
| FY2026 | f5984e819a4724d7.xlsx | 40611, 40612 | Tighe & Bond, $18,800 and $28,200, account GIS25 |

Caveats:
- The rows do not say what was bought. A link between GIS20 and the city's 2020 aerial layer, or between GIS25 and the 2025 layer, is an inference and needs a second record.
- The FY2025 file's title cell reads "FY 2024 FINAL as of 6/30/2025". The FY2026 file is the one named 20260626; its year label is inferred from that name and its invoice dates.
- Sanborn's row may be for something other than a flight.

## Other
- The city's map server has aerial layers for 2013, 2020 and 2025 (maps.springfield-ma.gov, WebGIS folder). No vendor or credit in the metadata read.
- City past solicitations: an Orthophotography Update RFP (no. 146, February 2008, before the 2016 cutoff). No imagery bid from 2016 on seen.
- Budget books FY20, FY23, FY25, FY26, FY27: no imagery appropriation found. Aerial Mapping and GIS appear as refunded 2007 debt.
- PVPC: no shared regional flight found in the 2026 draft work program, its mapping page or two site searches. This does not show there is none.
- State program: mass.gov refuses; not tried.

## Blocked or failed
- Blocked by robots.txt: none. The city's robots.txt disallows /assessors/ and /finance/assessors/, which were not fetched.
- 404 (guessed URLs): /finance/capital-improvement-plan, /it/gis, the FY21 budget book.
- COMMBUYS: searched by web search only; no Springfield imagery bid surfaced.

## Note for whoever commits
Full spreadsheet text dumps were cut to the imagery rows (excerpt_rows.py) because they name many individuals. The budget `.pdf.txt` files are about 1 MB each and .gitignore does not yet cover batch6 text.

## Three best next sources
1. Open Checkbook FY2019, FY2022, FY2023, FY2024 (same folder, `Open_Checkbook_OTPS_fy<year>.xlsx`): earlier Nearmap payments and the rest of GIS20.
2. City Council capital orders or the capital improvement plan behind accounts GIS20 and GIS25; also springfieldma.portal.opengov.com (check robots.txt first).
3. COMMBUYS or the city's Office of Procurement for the WSP USA, Tighe & Bond and Nearmap orders (state contract or on-call engineering).
