# Discovery role (v2.2, 2026-12-21)

You find official sources that record imagery purchases by one New York jurisdiction. You do not extract amounts.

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

Budget: about 40 searches and fetches or 25 minutes, whichever comes first.

Use only freely accessible official records. Never file a FOIL request, create an account or pay for anything. Do not edit any file outside your run folder; do not commit. Write any helper script you need inside your run folder too: other discovery agents run at the same time, and a script in a shared place can be overwritten by theirs.

## Changes

- v2.2 (2026-12-21): short scans are read by OCR during the fetch; redirects are checked against the new host's robots.txt.
- v2.1 (2026-12-07): helper scripts stay in the run folder (batch 2: two parallel agents shared one and Monroe's log lines landed in Dutchess's folder).
- v2 (2026-12-06): every fetch goes through `tools/fetch.py` (the v1 Chemung run made two requests before reading a subdomain's robots.txt); start from the Open Book imagery contract dates; save files so extraction can read them. See `prompts/CHANGELOG.md`.
- v1 (2026-12-06): first version, run once on Chemung County.
