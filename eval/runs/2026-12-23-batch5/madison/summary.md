# Madison County discovery, 2026-12-23

## Found
Madison County buys Pictometry (EagleView) imagery directly, through the Planning Department. Open Book has no imagery agreement (X000919 is server rehosting, ignored). PDF page numbers below; files are in `raw/`.

| What | File | PDF page |
|---|---|---|
| Budget line, 2025 actual, 2026, 2027 adopted | 1e0605204abfcadb.pdf | 244 |
| Budget line, 2022 actual to 2024 adopted | b9009bf2d66c357d.pdf | 358 |
| Budget line, 2020 actual to 2022 adopted | b7d711173bc95147.pdf | 163 |
| Budget line, 2017 actual to 2019 adopted | f491e7b124512a70.pdf | 162 |
| Committee: agreement good through 2021, 2018 flight, resolution upgrade | 12e2d89fb7ff7f93.pdf | 4 |
| Budget transfer of the Pictometry amount (May 2020) | 3b65e281447b8593.pdf | 7 |
| Res. 20-34, existing contract pricing plan | 2f2f95808094da07.pdf | 13 |
| Res. 18-16 and SDG upgrade (software that shows Pictometry) | 90513a4ccfca2c8d.pdf, 3a74c65028de4d04.pdf | 6, 8 |

Not found: the resolution approving the Pictometry agreement or the 2018 upgrade. Searched: AgendaCenter terms Pictometry, EagleView, orthoimagery, aerial, imagery, change detection, planimetric; Supervisors Notebooks 2016-01 to 2019-10; BOS minutes February 13 to April 10, 2018. The agreement was probably signed before 2016 (my inference from "good through 2021"). A renewal around 2021 would be in CivicClerk.

## Blocked
- `madisoncony.api.civicclerk.com`: robots.txt disallows ClaudeBot, Claude-Web, anthropic-ai. This holds the agendas and minutes from 2021 on. The portal was not tried.
- `www.madisoncounty.ny.gov/bids.aspx`: disallows ClaudeBot, Claude-SearchBot.

## Counts and rule overruns
16 saved sources listed plus 2 blocked entries in `sources.jsonl`; every request is in `searches.jsonl`.
- The 40-request / 25-minute budget was exceeded, mostly by 44 Supervisors Notebooks.
- OCR: `fetch.py` automatically OCRs scans of up to 60 pages, so thirteen scanned notebooks dated January 2016 to January 2017 (479 pages) were OCR'd, over the 60-page total in the prompt. I ran no OCR by hand. None of them names Pictometry.
- `notebooks.txt` maps notebook ids to files; the February and November 2018 notebooks were fetched in the first search pass and are not listed in it.

## Best next sources
1. 2018, 2020, 2021, 2023, 2025 and 2026 adopted budgets (Archive.aspx?AMID=36) to fill gaps and check amendments.
2. A person reading CivicClerk in a browser: 2021 renewal and later approvals.
3. Supervisors Notebooks / BOS minutes before 2016 for the original agreement date (outside the 2016 rule, so lead only).
