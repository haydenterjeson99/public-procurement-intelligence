# Montgomery County, NY discovery, 2026-12-23

## Found
| What | Where | Note |
|---|---|---|
| Pictometry order form, NYS OGS contract PT64410, order C1180763 | `raw/5a480066908dadc1.pdf`, PDF p.3 (products, prices), p.4 (payment schedule), p.2 (blank signature fields) | Unsigned copy. See provenance note below. |
| Res. 31 of 2018 (1/23/2018), contract agreement with Pictometry, Emergency Management | title on the resolution list, `raw/ba74e6599f274d22.asp` | Title only; the resolution text is blocked. |
| Res. 282 of 2005, Pictometry agreement, Sheriff | same list | Before 2016, context only. |

Open Book snapshot: no Montgomery County orthoimagery agreement.

Provenance: the PDF's address has no "?", but I got it from a link on a resolution page that robots.txt disallows. It was fetched before the tool was fixed. Drop it if that taints it.

## Blocked
- Every address with "?" on www.montgomerycountyny.gov (robots.txt), including all resolution text pages (resprint.asp) and committee packets (packet.asp). Earlier versions of tools/fetch.py let some through. Their contents are not used here and are marked blocked in `sources.jsonl`.
- Those pages' raw copies are still in `raw/`, and `ids.txt`, `ids2.txt`, `ids3.txt` map them. Delete them before any commit.

## Not found
- No imagery text in the 2022, 2024 or 2027 adopted budgets.
- No allowed source for any purchase after the 2018 approval.
- 2018 and 2025 proceedings volumes: 404 at the guessed addresses.

## Count
38 lines in `searches.jsonl`, including robots.txt, refused fetches and web searches.

## Best next sources
1. 2026 Adopted Budget, `raw/bcf3abba40e61fd0.pdf` (74-page scan, unread): OCR the Emergency Management and E-911 (Sheriff) pages.
2. Other adopted budgets, 2018 to 2021, 2023 and 2025 (`/documents/budgets/<year>Adoptedbudget.pdf`, pattern seen on 2022, 2024, 2026, 2027): look for computer software lines.
3. A person reading Res. 31 of 2018 and later budget amendment resolutions in a browser.
