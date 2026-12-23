# Orleans County, discovery, 2026-12-23 (batch 6)

## Found (county documents)
All files are under `eval/runs/2026-12-23-batch6/orleans/raw/`. Page numbers are PDF pages.

- **Approval, 2026.** Minutes of 2026-01-27, Res. 71-126 (`2f713517475d64cb.pdf`, heading p25, text p26; p26 image checked): agreement with Pictometry International Corp., dba Eagleview, for 3 flyovers over nine years at $39,140 a year, divided among county and towns; county cost $10,000 a year. Adopted 7-0. It says the last county flyover was more than 5 years earlier.
- **Earlier program, budget books.** Revenue account 01.1355.2211 "Real Property - Pictometry":
  - 2013-2015: $18,271 (2018 book, `ea666fd7508b349a.pdf` p34)
  - 2016-2019: $29,309 (same page; 2019 book `4db27eefbc8b992b.pdf` p35)
  - 2020-2023: $31,155 (2020 book `f211b59fe4a693ac.pdf` p24; 2021 `9d88fcde1701af1c.pdf` p26; 2022 `5a7ce55dd71905d5.pdf` p28; 2023 `b3c51f5cb3d57cc8.pdf` p28)
  - 2024 on: $0 (2024 `59d8e6d546c35d22.pdf` p30; 2025 `3315ce830ef95ffc.pdf` p29; 2026 `dc510feba0abca82.pdf` p28)
- **Matching expense line (inference).** Account 01.1355.0432 "Misc. Contracts/Agreements" is $25,271 (2013-2015), $36,309 (2016-2019), $38,155 (2020-2023), $0 from 2024 (`ea66...` p35, `4db2...` p36, `f211...` p24, `59d8...` p30). It moves with the Pictometry revenue and is $7,000 above it in each period, so it very likely holds the Pictometry payment. The budget does not say so. Do not record it as the contract price.
- These are budgeted figures, not payments.
- 2027 budget (`83b99e1e83081f47.pdf` p29): no Pictometry revenue line and no 0432 line, although the 2026 agreement is in force. Where the county's $10,000 is budgeted is unknown.
- Open Book ITS snapshot: no Orleans rows (batch 5).

## Counts
40 limit; 39 lines in searches.jsonl (includes 3 logged web searches and robots.txt reads). Budget books read: 2018-2027, all with text layers, no OCR. 15 full-legislature minutes read: 2021-02-24, 2021-03-24, 2021-12-20, 2022-12-19, 2023-12-19, 2025-10-28, 2025-11-18, 2025-12-16, 2026-01-27, 02-17, 03-24, 04-28, 05-26, 06-23, 12-15. Only 2026-01-27 had an imagery term.

## Not covered or blocked
- Most minutes from 2021 on were not read (the index has several dozen more, plus committee minutes).
- Minutes and proceedings for 2016-2020: the county page links none. Guessed "YYYY Proceedings.pdf" addresses for 2016, 2019 and 2020 returned 404, including the 2020 copy search engines list. So the approvals of the earlier agreements were not read.
- genesee county site refused robots.txt in batch 5; not retried.
- Town of Barre joining the 2026 program appeared only in a search result from citizenportal.ai (unofficial, not opened, unverified).

## Best next sources
1. 2019 and 2015 approvals: 2015 and 2019 Books of Proceedings, or the Real Property Tax Services annual report (a person may need to ask the Clerk of the Legislature).
2. Town board minutes approving the 2026 cost share (Barre first, about February 2026), for the per-town split.
3. 2026 Administration & Finance committee minutes, January (same index as the legislature minutes), for the county/town split and first-flight year.
