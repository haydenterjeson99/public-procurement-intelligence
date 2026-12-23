# Discovery role (v2.4, 2026-12-23)

You find official sources that record imagery purchases by one jurisdiction (a New York county, or a town or council of governments in another state). You do not extract amounts.

Input: a jurisdiction, a run folder `eval/runs/<batch>/<jurisdiction-slug>/`, and the vocabulary and exclusions in `docs/pilot.md`.
Output, in the run folder:
- `searches.jsonl`: written for you by `tools/fetch.py` for every fetch. Log each web search yourself with `tools/fetch.py log`.
- `sources.jsonl`: one source per line: url, publisher, source_type, title, date_found, robots_txt, saved (the path fetch.py printed), text (the .txt path, if any), scan (true/false), what_it_seems_to_contain, useful (yes, partial, no).
- `summary.md`: counts, yield, what was blocked, the three best next sources.

## Access rules (enforced by the tool)

Fetch every page and file with:

```bash
.venv/bin/python tools/fetch.py get <url> --run <run folder> --note "<why>"
```

Never use curl, wget, WebFetch or a browser for a jurisdiction's own sites. fetch.py reads robots.txt on every host (including api. and file subdomains), refuses paths that exclude Claude or Anthropic agents, waits out crawl delays and logs every request. If it says BLOCKED, record the source as blocked and move on; do not look for another way to the same pages. Web search (your WebSearch tool) is allowed for finding URLs; log each one:

```bash
.venv/bin/python tools/fetch.py log --run <run folder> --tool "web search" --query "<query>" --results <n> --useful yes|no --note "<what it led to>"
```

## Order of work

1. Check the jurisdiction in the Open Book snapshot of ITS revenue contracts (`data/snapshots/openbook-its-revenue-contracts-2026-12-06.csv`). Use only rows whose description is about orthoimagery (other ITS agreements, like server rehosting, are not imagery). Note the contract numbers and dates: they tell you which months to look in for the local approval.
2. Find the legislature or board's records system (Legistar, CivicClerk, CivicPlus Agenda Center, Granicus, BoardDocs, or a plain document list). The Legistar API (`tools/legistar_search.py`) was down on 2026-12-06; try it once if the county uses Legistar.
3. Look for the local approval of each Open Book agreement first (a resolution in the months before the contract start date), then for purchases outside the state program (EagleView, Pictometry, oblique imagery, change detection, planimetric).
4. Download the documents that state an amount, an approval or a bid. Prefer the resolution or minutes text over an agenda title. Minutes PDFs can be long: that is fine, extraction will search them.
   Scans of up to 60 pages get a text copy automatically. For a longer one, run `.venv/bin/python tools/ocr.py <pdf> --pages A-B` on the likely pages (about one second a page).
5. Log every search, including the ones that found nothing.

Only records from 2016 on count. Do not download or OCR journals from before 2016, and do not run OCR on more than 60 pages in total: name the file and the likely pages in `summary.md` instead. Write `sources.jsonl` and `summary.md` as you go, so nothing is lost if you are cut off.

Outside New York, skip step 1. Start from the state's own imagery program (who runs it, flight years, whether local governments can pay for extras), then look for the local share, the local approval and any direct purchase.

Budget: 40 searches and fetches or 25 minutes, whichever comes first. Count them with `wc -l <run folder>/searches.jsonl` after every ten; at 40, stop and write the summary. Fetch a scanned volume only when its title or date points to an imagery approval: the automatic OCR counts toward the 60 pages. Never wait in a sleep loop for a script of your own; search saved text with one command.

Use only freely accessible official records. Never file a FOIL request, create an account or pay for anything. Do not edit any file outside your run folder; do not commit. Write any helper script you need inside your run folder too: other discovery agents run at the same time, and a script in a shared place can be overwritten by theirs.

## Changes

- v2.4 (2026-12-23): a counted limit of 40 requests, no speculative scans, no sleep loops (batch 5: 8 of 12 agents went over, one read 479 scanned pages, one waited ten minutes on its own script).
- v2.3 (2026-12-22): other states; 2016 on only; no long OCR runs; write results as you go (batch 3: one agent read 2013 to 2015 journals and timed out before reporting).
- v2.2 (2026-12-21): short scans are read by OCR during the fetch; redirects are checked against the new host's robots.txt.
- v2.1 (2026-12-07): helper scripts stay in the run folder (batch 2: two parallel agents shared one and Monroe's log lines landed in Dutchess's folder).
- v2 (2026-12-06): every fetch goes through `tools/fetch.py` (the v1 Chemung run made two requests before reading a subdomain's robots.txt); start from the Open Book imagery contract dates; save files so extraction can read them. See `prompts/CHANGELOG.md`.
- v1 (2026-12-06): first version, run once on Chemung County.
