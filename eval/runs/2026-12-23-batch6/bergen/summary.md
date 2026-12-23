# Bergen County, NJ: discovery summary (2026-12-23)

Requests: 35 of 40 (lines in searches.jsonl, including robots.txt reads and web searches). Sources listed: 12. No downloads of PDFs, so there are no page numbers; resolution text is in raw/*.json.txt.

## Found
Board resolutions from the county's Legistar API (cobergennj). All amounts are "not to exceed" or contract cost as stated in the resolution.

| Resolution | Passed | Vendor | Amount | Text file |
|---|---|---|---|---|
| 692-20 | 2020-10-07 | Nearmap | $40,000 (two years) | eval/runs/2026-12-23-batch6/bergen/raw/b983fb75ab1927a7.json.txt |
| 904-22 | 2022-10-06 | Nearmap | $22,000 | eval/runs/2026-12-23-batch6/bergen/raw/07200820b0623303.json.txt |
| 1399-23 | 2023-11-29 | Nearmap | $23,000 | eval/runs/2026-12-23-batch6/bergen/raw/e6ed365813d76ecb.json.txt |
| 1439-24 | 2024-12-04 | Nearmap | $25,070 | eval/runs/2026-12-23-batch6/bergen/raw/a023c7e310444641.json.txt |
| 1527-25 | 2025-11-12 | Nearmap | $27,326.30 | eval/runs/2026-12-23-batch6/bergen/raw/9189a9d43f6e5364.json.txt |

Res. 692-20 says the county's imagery then in use was dated 2013, which suggests no county imagery purchase from 2016 to 2019. Title searches showed no Pictometry, EagleView, Vexcel or Sanborn matter.

Partial: matter 3361 (193-19, meeting 2019-03-06), Neglia Engineering aerial mapping and surveying at Soldier Hill Golf Course. Only the title was read, in the first title search JSON.

Excluded: Res. 1083-18 (SHI "Geospatial Analytics" SaaS, $100,000, Purchasing Division) and the Geospatial Analytics Inc. maintenance resolutions (public works, "Analytics Inspection"); neither states imagery.

## Blocked
Nothing. bergencountynj.gov robots.txt allows access; webapi.legistar.com has none. Legistar returned no attachments for the five Nearmap matters, so vendor proposals and schedules were not seen. The API tools in tools/ were not used; every API call went through tools/fetch.py.

## Not checked
Legistar body text is not searchable by title filter, so an imagery purchase with a generic title and another vendor number could be missed. No 2021 Nearmap action appeared (692-20 covered two years). Bill lists, budgets and capital plans were not opened. State flights after 2020 were not confirmed.

## Best next sources
1. The county's 2020 capital ordinance for account 04-215-20-11 (GIS imagery appropriation).
2. Board bill or payment lists for vendor 26071 (Nearmap), and any 2026 renewal agenda (due about November 2026; none appeared in the title searches).
3. NJOGIS state contracts page, for whether counties can buy extras on statewide flights.
