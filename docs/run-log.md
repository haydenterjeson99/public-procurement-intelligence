# Run log

Factual record of each working session. Kept by Claude.

## 2026-12-06: Session 1

Model: Claude Opus 5.5 (main session) with two web-fetch subagents for page reading.

What existed: nothing. The project was created today (folder, private GitHub repo, README, CLAUDE.md, plan copied from the Google Doc).

What was done:
1. Read the state orthoimagery program pages (gis.ny.gov). They list which counties were flown each year but say nothing about upgrade terms or vendors.
2. Tried Ulster County first. Its legislature site's robots.txt blocks ClaudeBot, Claude-SearchBot, anthropic-ai, GPTBot and ChatGPT-User. One page (Resolution 393 of 2021) had already been fetched with a generic browser user agent before robots.txt was read. After reading it, Ulster was dropped from automated research. All later requests used the user agent `ppi-research/0.1 (Claude Code)`.
3. Albany County's old document links (from search engines) all returned 404. The legislature now publishes through Legistar. The Legistar Web API returned matter 24-732 and 21-080 with their attachments.
4. Traced the 2024 upgrade from commitment letter (2024-02-29) to legislative approval (2024-11-12) to the state contract X000827 in Open Book (approved 2025-03-03). See docs/trace-albany-county-2024-ortho-upgrade.md.
5. Open Book New York, filtered to ITS revenue generating contracts, lists 17 orthoimagery agreements from 10 counties and New York City, 2016 to 2026. This is the statewide index of county upgrade purchases over $25,000.
6. Open Book vendor searches found the state's imagery vendor contracts: Axis Geospatial C300036 (2014 to 2020) and Sanborn C000567 (2020 to 2027) and C000835 (2026 to 2031). Also an OGS centralized contract with Pictometry, PT64410 (amendments 2012 to 2019).
7. Searched the City of Albany and Town of Bethlehem agenda centers. No municipal action on imagery found. One "imagery" hit was about murals.

Records verified (each against the source document text):
- Albany County Resolution 732 of 2024: adopted 2024-11-12, ITS agreement not to exceed $41,000, term to 2025-12-31.
- Albany County RLA TMP-5876: 100% county funds, appropriation A 8020 4 4046.
- Albany County commitment letter, 2024-02-29: $41,000 estimated option cost.
- Draft ITS agreement X000827: 0.5 ft over 10 named municipalities and parts of 3 more.
- Open Book: X000827, Albany County, $41,000, 2025-03-03 to 2025-12-31.
- Albany County Resolution 80 of 2021: Bethlehem up to $9,700, City of Albany up to $5,950; budget amendment $15,650. (Corrected in Session 2: the $41,000 ITS ceiling is only recited as a request, not authorized.)
- Open Book: Sanborn C000567 $7,580,000 current amount, $7,576,195.10 spent.

Not verified: any payment amount or date; which vendor contract produced the 2024 Albany upgrade; Resolution 56 of 2017 (scanned PDF, not OCR'd).

FOIL: none filed. Leads L-001 to L-004 may need FOIL; Hayden put FOIL on hold on 2026-12-06.

Tools written: `tools/legistar_search.py`, `tools/legistar_matter.py`.

Data: raw downloads in `data/raw/` (gitignored, fingerprinted in registry/sources.csv). Small public snapshots in `data/snapshots/` are committed.

## Reproduce

```bash
cd ~/Projects/public-procurement-intelligence
python3 -m venv .venv && .venv/bin/pip install pypdf xlrd
python3 tools/legistar_search.py albanycounty Imagery Aerial Ortho Pictometry EagleView Planimetric "Change Detection" Lidar
.venv/bin/python tools/legistar_matter.py albanycounty 7991 --save data/raw/albany
.venv/bin/python tools/legistar_matter.py albanycounty 3379 --save data/raw/albany
```

Open Book export (ITS revenue generating contracts):

```bash
curl -sL -A "ppi-research/0.1 (Claude Code)" -o data/raw/openbook/its-revenue-contracts.csv "https://wwe2.osc.state.ny.us/transparency/contracts/contractresults.cfm?DocType=csv&a=OFT01&ac=&v=&vo=B&cn=&c=X&selOrigDateChoiceOperator=0&txtOrigFromDate=&txtOrigToDate=&selCTDateChoice=0&selCTDateChoiceOperator=0&txtCTFromDate=&txtCTToDate=&selContractAmountChoice=0&txtContractAmount1=&txtContractAmount2=&b=Search"
```

## 2026-12-06: Session 2, pipeline half and labeling set

Model: Claude Opus 5.5 (main session only, no subagents).

What was done:
1. Labeling set: 15 public documents in `eval/sources/` with SHA-256 fingerprints, one blank label sheet each in `eval/docs/`, field rules in `eval/README.md`. Nine Albany County records, three Warren County resolutions, one Open Book export, one City of Albany council resolution with no procurement facts (it mentions "imagery" in another sense), and one scanned Albany resolution from 2017.
2. Warren County added as a second county for the labeling set. It publishes single-resolution PDFs. Its resolutions authorize $86,200 for spring 2022 and spring 2023 imagery, while Open Book shows X000738 at $66,406.60 (lead L-010). Resolution 86 of 2026 authorizes $32,000 with no Open Book contract yet (L-011).
3. Checked eight other Open Book counties (all but Ulster) plus Dutchess for a Legistar API: none under the obvious client names.
4. Schema v1 in DuckDB (`schema/schema.sql`), loader `pipeline/build.py`, 15 tests in `tests/test_pipeline.py`.
5. Loaded: 24 sources, 25 jurisdictions, 15 organizations, 22 projects, 31 events, 40 evidence rows, 19 contracts. 20 events came from Open Book snapshots; 11 are curated with quoted passages.

Checks:
- Two builds gave identical counts.
- All 14 quoted passages with a local text copy were found in their sources. 24 citations are renderings of API or CSV rows and were not text-checked; 2 cite the scanned commitment letter.
- Tests cover: identical repeat builds, X000827 counted once though it appears in two sources, amendments kept apart (C000567: $7,000,000 original plus $580,000 amendments), no payments without a payment record, a village inside its town, buyer kept apart from service area, no unit price without a documented area, an inferred link labeled as inferred, a missing amount staying NULL, a paid event with the wrong amount type failing, an event without evidence failing, a duplicate entry failing, a made-up passage failing, and a closed solicitation not counted as open. All 15 pass.

Not done: the four research roles and the baseline comparison (waiting for labels); Parquet exports are built locally in `build/` and not committed.

## 2026-12-06: Session 2, role comparison

Models: Claude Opus 5.5 (main session, reference key, scoring); subagents on the `sonnet`, `haiku` and `opus` aliases.

What changed first:
- Hayden decided against hand labels. The blank label sheets (`eval/docs/`) were removed. Runs are scored by `eval/score.py` against the documents (quote in document, amount in quote) and against a reference key made by the main session (`eval/reference/key.json`, 36 facts, D14 has none).
- Role prompts written in `prompts/`: a shared Fact contract, extraction, verification, integration, baseline single pass, and discovery (not run).

Runs (each once, outputs in `eval/runs/2026-12-06/`):
- Baseline, Sonnet: 33/33 reference amounts, 0 extras, 0 unsupported, stage 31/35, buyer 35/35, grouping F1 1.0. 86,713 tokens, 37 s.
- Extraction, Haiku: 33/33, 3 extras (budget-amendment line pairs), stage 31/36, buyer 30/36 (blank on Open Book rows). 109,055 tokens, 103 s.
- Verification, Opus: stage, amount type and buyer 36/36; 15 corrections, 1 addition, 4 extras. 98,292 tokens, 75 s.
- Integration, Sonnet: grouping F1 1.0, 9 groups. 66,007 tokens, 15 s.

Correction found by the run: Resolution 80 of 2021 recites the $41,000 ITS request only in a WHEREAS clause and does not authorize it. The key, `data/verified/albany-county.yaml` and the trace said it did. All three were corrected; the event is now `alb-2021-ortho-upgrade/requested`, stage planned.

Limits: the key is Opus-made, the same family as the verifier; the D06 key change came from the verifier's reading; no dollar cost; 15 short documents; one run per configuration; discovery untested.

Write-up: `eval/results/2026-12-06.md`.

## 2026-12-06: Session 3, the map

Model: Claude Opus 5.5 (main session only, no subagents).

What was done:
1. Boundaries: NYS Civil Boundaries FeatureServer (NYS GIS Clearinghouse), service description "Publication Date: March 2026". No robots.txt on nysgeohub.ny.gov or gisdata.ny.gov (both 404). Downloaded Counties Shoreline (62), Cities Towns (995: 62 cities, 933 towns) and Villages (532) as GeoJSON simplified to 0.0004 degrees, with `tools/fetch_boundaries.py`. Files and `meta.json` in `data/boundaries/`.
2. Schema v2: all 1,589 places load from the boundaries with stable IDs. Ten town names repeat across counties and get the county appended. New table `jurisdiction_within`: 76 villages span two or more towns (Ballston Spa: Ballston and Milton). The build checks every hand-entered jurisdiction against the boundaries.
3. Payments: Open Book's results page shows "Spending to Date" for ITS's Sanborn contracts: $7,576,195.10 on C000567 and $395,259.05 on C000835, as of 2026-12-06. The CSV exports used before do not carry that column. Saved both pages (S-NYS-007, S-NYS-008) and loaded each as one paid event (cumulative, not a single payment). County revenue agreements show $0.00, which is expected because the money goes to the state.
4. Summary queries in `queries/` (awards by buyer, vendor, product; unit prices; deadlines), run by `pipeline/queries.py`.
5. Map in `site/`: plain HTML, CSS and JavaScript, no libraries or tile servers. County selection, municipal drilldown with villages inside their towns, a detail panel kept apart by role (buyer, contributor, service area), coverage labels with the next source to check, an opportunities view, summaries and a table view. Open Book contract numbers link to the contract's own results page.

Checks:
- Two builds gave identical counts (test). 25 tests pass, 10 of them new: boundary counts, a village in two towns, a jurisdiction that disagrees with the boundaries failing, drilldown, empty state for Hamilton County, buyer vs service area vs contributor, X000827 listed once on the site, every event linking to a source, no open bid, one shape per place. The old "no payments" test was rewritten: payments must come from a Spending to Date record, and no county project has one.
- Spot checks against live Open Book: C000567 $7,580,000.00 (site: $7,000,000 plus $580,000 amendments), X000738 $66,406.60, X000829 $166,751.89, X000827 $41,000.00, terms matching.
- Browser checks: state view, Albany County drilldown, Bethlehem, Menands, Ballston Spa, Hamilton, Ulster (blocked), coverage colors, opportunities empty state, summaries, table (77 rows, 1,590 with "show all"), keyboard focus on the 62 county shapes.
- Link check: Warren, City of Albany, Bethlehem, gis.ny.gov and orthos.its.ny.gov links answer 200. All Albany County Legistar links failed on 2026-12-06 after working earlier the same day: the Legistar API returns "A network-related or instance-specific error occurred while establishing a connection to SQL Server", and the attachment host resets TLS connections. A Granicus outage; recheck with `tools/check_links.py`. Ulster was not fetched (robots.txt).

Fixed while testing: a requested $41,000 ceiling displayed as "authorized ceiling" (now "ceiling requested, not authorized"); the service-area note said "made and paid for" (no payment is documented); a year-only budget date displayed as 2024-01-01; Bethlehem's 2021 contribution was missing from its panel (contributor role added).

## 2026-12-06: after Session 3 (bids, new counties, branding)

Model: Claude Opus 5.5 (main session); subagents on `sonnet` and `opus` for the new-county test. Browser work in Claude in Chrome.

What was done:
1. NYS Contract Reporter (nyscr.ny.gov, no robots.txt): the ad list is public; details need a free login (not created). Open ads searched by title for orthoimagery, orthophoto, imagery, LiDAR, planimetric, photogrammetry, Pictometry, oblique, change detection, aerial, mapping: no imagery bid open. Closed ads (kept about two months) gave two Rockland County bids: CR# 2140294 "High Resolution Aerial Imagery & Geospatial Data Products" (issued 2026-10-27, due 2026-11-23) and CR# 2139730 street level imagery and LiDAR (issued 2026-10-08, due 2026-10-29). Saved as S-NYS-009.
2. Erie County (new): RFP #2025-050VF (issued 2025-12-05, due 2025-12-22, about 1,060 sq mi, three flights 2026 to 2030), committee agenda 2026-02-12, and Legislature Resolution No. 26 of 2026 (adopted 2026-02-26, 6-0) authorizing a contract with EagleView up to $811,668 and a carry-forward of $811,688. The county's text gives two RFP numbers (#2025-050VF and #2025-037VF) and the two amounts; both recorded as written.
3. Rockland County: its county and legislature sites return Akamai "Access Denied" to scripted requests; robots.txt (read in Chrome) does not disallow public pages. A search snippet points to a 2021 EagleView bond resolution up to $669,615 (lead L-012). Awards for the 2026 bids not found (L-013).
4. Build: quotes are now also checked against `data/text/<source_id>.txt`. All 27 local passages found. 27 tests pass.
5. New-county pipeline test: see `eval/results/2026-12-06-new-counties.md`. Both models found all four reference facts plus the carry-forward the hand record missed; Opus added two duplicates.
6. Site restyled with the brand guide (Newsreader, Inter, IBM Plex Mono from Google Fonts; Radar blue accent; PI mark; key-number tiles; method note). Opportunities view lists open and closed bids.
7. Licenses chosen by Hayden: MIT (code), CC BY 4.0 (data). Published on Cloudflare Pages at https://public-procurement-intelligence.pages.dev from `main`, output folder `site`. Checked live: map, key numbers and the Opportunities list (both Rockland bids, Erie RFP) load.

## 2026-12-06: dashboard, database ledger, weekly bid check, discovery test

Model: Claude Opus 5.5 (main session); one subagent on `sonnet` for the discovery test.

What was done:
1. Side panel: steps of a purchase are now one block each (stage, amount, date, contract number, source publisher) in place of a five-column table that wrapped and ran off the panel. The panel column is wider and stacks under the map below 960px. Stage and section names are in plain words. Open Book purchases get titles like "Chemung County: <description> (X000940)".
2. Database tab on the site: row counts per table with links to the CSVs on GitHub, and coverage by county.
3. The database only grows: `data/ledger.csv` lists every source, organization, project, event and lead ID loaded (126 at the start); a build missing one stops. `data/verified/site.yaml` hides records from the site without removing them. Every table is written to `data/export/*.csv`. See DATABASE.md. 4 new tests, 31 pass.
4. `tools/check_contract_reporter.py` searches 13 terms in open and closed Contract Reporter ads, saves `data/snapshots/nyscr-<date>.json`, appends new ads to `data/watch/nyscr-seen.csv`. First run: 26 searches, 5 ads, 2 look like imagery (the two Rockland ads already recorded). `.github/workflows/contract-reporter.yml` runs it every Monday and opens a GitHub issue for new imagery ads.
5. Discovery role test on Chemung County: 34 searches, 2 useful sources, no new purchase. The legislature portal (CivicClerk) blocks AI agents; budgets 2016 to 2023 are scans. Two requests went to the CivicClerk API host before its robots.txt was read; nothing from them was used. Results: `eval/results/2026-12-06-discovery.md`. Lead L-015 added.
6. Vermont scoping: robots.txt read on eight Vermont state hosts. vcgi, bgs, spotlight and tax.vermont.gov block ClaudeBot and anthropic-ai site-wide; vtbuys.vermont.gov disallows all agents; data.vermont.gov, geodata.vermont.gov and legislature.vermont.gov allow access. The open data portal's vendor payments dataset (p5kg-p2h8) has 14 Agency of Digital Services payments to The Sanborn Map Company, 2022 to 2026, saved as data/snapshots/vt-vendor-payments-sanborn-2026-12-06.json. Not loaded into the database. Plan: docs/vermont-scope.md.
7. The weekly Contract Reporter workflow was run once by hand on GitHub: it succeeded in 1m3s, found no ad not already seen, and so made no commit and opened no issue.

## 2026-12-07: research loop batch 2 (Saratoga, Dutchess, Monroe, Oneida)

Model: Claude Opus 5.5 (main session); discovery and extraction subagents on `sonnet`, the check on `opus`.

What was done:
1. Site check for the next counties with `tools/fetch.py robots`: Monroe, Dutchess, Saratoga, Oneida and Broome allow access. Westchester and Suffolk disallow ClaudeBot; Orange, Tompkins, Allegany and checkbooknyc.com answer 403 for robots.txt; ongov.net refused the connection. Queue updated.
2. Discovery v2 on four counties with no orthoimagery agreement in Open Book. 4 to 12 searches and 14 to 33 fetches each, rule breaks 0.
3. Extraction (one Sonnet pass over excerpts with meeting headers): 14 facts. The Opus check verified 7 and rejected 7, all as duplicates, and changed one stage (budget transfer: approved to budgeted).
4. Loaded: Saratoga County's Pictometry (EagleView) agreements (Resolution 294-2019, up to $500,000, reported in the 2023 text; contract signed 2020-01-27; Resolution 274-2023, up to $225,000) and Dutchess County's 2020 orthophotography (estimate $150,000; request $100,000; Resolution 2020020 transfer $100,000; $26,000 spent to date as of 2020-08-31). New leads L-019 to L-022. Coverage rows for all four counties.
5. The payment guard test now allows exactly one county payment record, the Dutchess capital report (S-DUT-003). The S-DUT-003 excerpt was rebuilt to include the "Expenditures to Date" header and its footnote, so the build can check them.
6. Scored with `tools/score_batch.py`; review in `eval/results/2026-12-07-batch2.md`. The header change worked: the check filled 0 dates (5 in batch 1).
7. Next change: extraction rule "one fact per event" (`prompts/baseline.md`, `also_in` field in `prompts/contracts.md`); discovery v2.1 keeps helper scripts in each agent's own run folder.

Not done: the 15-document regression rerun for the changed extraction prompt (do it before batch 3).

## 2026-12-21: New York City, scan reader, batch 3, northeast plan

Model: Claude Opus 5.6 (main session); discovery and extraction subagents on `sonnet`, the check on `opus`.

What was done:
1. Retest of the changed extraction prompt on the 15 fixed documents: 33 of 33 facts found or listed after one wording fix. Results: `eval/results/2026-12-21-regression.md`.
2. `tools/check_access.py` read robots.txt for 41 county sites (`registry/county-sites.csv`): 26 allow AI tools, 13 refuse, 2 (Fulton, Onondaga) could not be reached because this Mac's Python has an old TLS library.
3. `tools/fetch.py` now reads the new host's robots.txt before following a redirect. Before this fix, the first run of the access check followed redirects to the new home pages of counties that had moved, one request each, without reading those hosts' rules first. The check was rerun after the fix.
4. `tools/ocr.py` reads scanned PDFs with Tesseract and poppler (both free, installed with Homebrew). On two known scans every dollar amount matched. `pipeline/build.py` falls back to pdftotext for locked PDFs, which had been logged as scans.
5. New York City: four purchases loaded from City Record notices, six steps: Pictometry 2016 award $464,555.52; DOT Nearmap 2016 and proposed 2020 renewal $331,294.80; Finance Nearmap 2022, up to $203,000 proposed; DEP watershed imagery $1,681,300 proposed, tied by inference to Open Book X000891. Checkbook NYC refuses AI tools (403). The commit message for this step says five purchases; it counted the two DOT buys separately.
6. Batch 3: Steuben, Niagara, Chautauqua, Broome, Rensselaer. Review: `eval/results/2026-12-21-batch3.md`. New leads L-024 to L-027.
7. Rockland: no award found yet for its two 2026 bids (L-013 stays open).
8. Monroe: the 2019, 2022, 2025 and 2026 budgets were locked, not scans. Read; no price for Pictometry or Nearmap. The 2025 budget (p. 114) mentions new county-wide aerial imagery software with two flights a year. The 2016 and 2018 Proceedings (1,797 scanned pages) were read by OCR: no imagery terms.
9. Map: a contributor's share now names the contributor; a county is called blocked only when every source searched there is blocked.
10. Northeast plan: `docs/region-plan.md`. Payment records of Connecticut, Massachusetts and New Jersey were queried for it; nothing from them is in the database.
11. `tools/run_tests.sh` runs the 41 tests five at a time.

## 2026-12-22: more than one state, Connecticut, batch 4

Model: Claude Opus 5.6 (main session); discovery and extraction subagents on `sonnet`, the check on `opus`. Hayden approved the four-step batch.

What was done:
1. Extraction rule: an amount that appears only in a resolution's background clauses is planned. Retested on the 15 fixed documents and on batch 3's documents before use: `eval/results/2026-12-22-regression.md`.
2. The database has a `state` column on places, sources and leads, and a settings file per state (`pipeline/states.yaml`). The site opens on a map of nine states; New York's 37 earlier purchases, counts and shapes were compared before and after and were identical.
3. Connecticut: Census boundaries, the statewide contract 23OPM0266AA with Dewberry ($5,224,334, later raised to $5,732,123) and its 11 payments ($4,984,983.86). The running totals match the state's yearly contract reports for 2023 to 2026.
4. Batch 4: Putnam, Oswego, Jefferson, Sullivan and Wayne counties; Naugatuck Valley and Greater Bridgeport councils; Town of Greenwich. Review: `eval/results/2026-12-22-batch4.md`. New leads L-028 to L-034.
5. The Capitol and South Central councils and the cities of Stamford, New Haven and Hartford refuse AI tools, so they are recorded as blocked.
6. Two source numbers were reused by mistake and two of Greene County's excerpt files overwritten; both were restored before any commit, and the build now checks for it.
7. The site shows "responses due" for a bid whose issue date is unknown, and says when a ceiling is per year.

## 2026-12-23: Massachusetts, batch 5, Connecticut's bid board

Model: Claude Opus 5.6 (main session); discovery and extraction subagents on `sonnet`, the check on `opus`. Hayden approved the four-step batch.

What was done:
1. Massachusetts: Census boundaries (14 counties, 351 cities and towns), three statewide flights, 17 payments to NV5 Geospatial ($1,223,184.65, tied to the 2023 and 2025 flights by inference) and two Attorney General payments to Nearmap ($35,100). The payment importer now reads both states' row layouts.
2. Five New York counties: Livingston, Orleans, Wyoming, Cattaraugus and Madison. Nassau and Schenectady refuse AI tools and were replaced by the last two.
3. Three Connecticut places: the Western and Southeastern councils and Norwalk. Stamford's two 2024 requests for proposals came from the state bid board.
4. Boston, Cambridge and the Boston area's regional planning council. Review of the batch: `eval/results/2026-12-23-batch5.md`. New leads L-035 to L-047.
5. MetroCOG's December 22, 2026 meeting page has the agenda only. The vote and price for the 2027 flight are not posted (L-029 stays open).
6. The weekly bid check also searches CTsource. A run started by hand on 2026-12-23 passed. Staff phone numbers and emails are removed before a snapshot is saved.
7. The New York payment note no longer lists county spending as if it were the state's Open Book payments.

## 2026-12-23: New Jersey, batch 6, the robots.txt fix, the Massachusetts bid site

Model: Claude Opus 5.6 (main session); discovery and extraction subagents on `sonnet`, the check on `opus`. Hayden approved the four-step batch.

What was done:
1. New Jersey: Census boundaries (21 counties, 564 municipalities), the 2020 and 2025 statewide flights, and Bergen, Monmouth and Ocean counties. No statewide price was found. The state's yearly payment totals show none tied to imagery.
2. A bug in `tools/fetch.py`: Python's robots.txt reader ignores wildcard rules. It had wrongly refused PDFs on Revize-hosted sites (Oswego, Orleans, Otsego, Quincy) and wrongly allowed 23 pages that the sites' rules refuse: 16 on montgomerycountyny.gov, 4 on jeffersoncountyny.gov and 3 on finance.quincyma.gov. None of the 23 backs a published record. The 16 Montgomery copies were deleted. The tool now follows RFC 9309, with tests, and every past fetch was rechecked.
3. Oswego (batch 4) and Orleans (batch 5) were reopened, and both had purchases.
4. Clinton, Otsego, Herkimer, Montgomery and Delaware counties: no purchase loaded. Worcester and Quincy: none loaded. Springfield: three Nearmap payments.
5. The weekly bid check reads the titles of all open bids on COMMBUYS. A run started by hand on 2026-12-23 passed; 802 bids read, none for imagery.
6. MetroCOG's vote and price for the 2027 flight are still not posted (L-029 stays open). New leads L-048 to L-056.
7. A budget line that is money coming in is now labeled "Income expected in a budget".

## 2026-12-23: Vermont, batch 7, New Jersey's bid site

Model: Claude Opus 5.6 (main session); discovery and extraction subagents on `sonnet`, the check on `opus`. Hayden approved the four-step batch.

What was done:
1. Vermont: Census boundaries (14 counties, 10 cities, 242 towns, 30 villages, 4 gores), the 2016 to 2020 and 2021 to 2025 photo programs, the 2023 lidar scan, and 39 payments ($2,865,422.94). Four payments to Sanborn name only the map office, so they are a separate purchase with the product not stated. Three payments listed under the name AppGeo carry Sanborn's vendor number and repeat three Sanborn payments; they are shown under the name the ledger gives.
2. Vermont's ledger has no contract number, so a payment is tied to a purchase by its purpose line and company, and photo payments are marked as placed by inference. Rows for these companies with other purposes were left out, including two to Greenman-Pedersen that name only the map office ($24,738.08).
3. New York: Lewis ($306,545 over six years, and a $400,000 lidar request for 2028) and Tioga ($192,368 for 2022 to 2026), both with Pictometry (EagleView). Essex, Franklin and Schoharie: no purchase found.
4. New Jersey: Cape May's $144,203 award to Pictometry of December 15, 2026. Burlington uses Nearmap through a regional commission, with no price. Hunterdon and Essex: no purchase found. The 2020 statewide flight now names its company, Quantum Spatial, and the five agencies that paid.
5. The Cape May search reported that the vote was missing. The final agenda records it: resolutions 694-26 through 717-26, three in favor, two absent.
6. The weekly bid check reads New Jersey's bid site. A run started by hand on 2026-12-23 passed.
7. `tools/fetch.py` now stays out of a site whose robots.txt answers with a server error.
8. MetroCOG's vote and price for the 2027 flight are still not posted (L-029 stays open). New leads L-057 to L-064. Review: `eval/results/2026-12-23-batch7.md`.

## 2026-12-23 and 2026-12-29: Pennsylvania, batch 8, the keep-searching skill

Model: Claude Opus 5.6 (main session, which also did discovery and extraction); the check by a separate agent on `opus`. Hayden approved publishing on 2026-12-29.

What was done:
1. Pennsylvania: Census boundaries (67 counties, 963 boroughs, 56 cities, 1 town, 1,545 townships, 6 home rule municipalities). Twelve boroughs and cities cross a county line and are listed once in each county.
2. Purchases by a group that governs no single place now count under the group's home state (`state` on organizations).
3. Loaded: the state emergency agency's photo program, the 2017 shared Pictometry flight around Philadelphia, the Delaware Valley commission's 2025 photos, and Gloucester County, New Jersey's 2018 and 2019 Pictometry approvals ($36,190 each).
4. Chester, Lancaster, Camden, Sussex, Cumberland, Hamilton and Tioga: no new purchase. Montgomery County, Pennsylvania refuses AI tools.
5. Greater Bridgeport: draft minutes posted by 2026-12-29 record a unanimous vote on December 22, 2026 for the spring 2027 flight. Planned total $71,495.91.
6. The work stopped on 2026-12-23 before a second reader had checked it. The check on 2026-12-29 changed the product on Gloucester's two facts and led to fixes in the Pennsylvania records. Review: `eval/results/2026-12-23-batch8.md`. New leads L-065 to L-074.
7. One test expected Hamilton County to be unreviewed. It now picks any New York county with no coverage row. 61 tests pass.
8. The weekly bid check ran on 2026-12-28: no new imagery bid.
9. New: `tools/where_we_are.py`, `docs/next.md` and the `keep-searching` skill (`.claude/skills/keep-searching/`). `registry/queue.csv` has a state column, ten Pennsylvania counties and the ten New Jersey counties not yet searched.
10. A fresh agent followed the skill's first steps as a test. It found a command that failed as written and missing file details, now fixed. It also found that both Westmoreland County sites refuse AI tools, so that county is marked blocked. `tools/score_batch.py` now replaces a batch's rows when run again.

## 2026-12-29: batch 9, five Pennsylvania counties

Model: Claude Opus 5.6 (main session); discovery and extraction subagents on `sonnet`, the check on `opus`. Hayden ran `/keep-searching`.

What was done:
1. Searched Adams, Blair, Carbon, Elk and Greene. Each had a lead from a search result; four of the five were confirmed in county records. Greene's $83,769.90 a year (L-073) was not found.
2. Loaded nine purchases, 26 steps and 23 sources. Agreements: Adams $432,245.25 (2019), $4,050 ceiling (2019) and $369,210 (2025); Greene $359,852.46 (2020, with the added elevation survey); Carbon $109,488.89 (2017) and $21,420 a year for six years (2023); Blair $127,099 a flight for up to three flights, plus online access at $2,200 a year; Elk $2,500 for one year (2026).
3. Payment records: five yearly spending figures from Carbon's budget line for aerial photography ($88,519.67 in all), which names no company, and $2,200 that a Blair resolution says was already paid.
4. Carbon's file host was wrongly listed as closed in the brief, after a check of its front page only. Its rules allow PDF files. The county was searched a second time the same day.
5. `tools/fetch.py robots` now says when a site that refuses its front page allows PDFs. The saved rules of every earlier host were checked for the same mistake: the other five hosts of this kind were already reopened in batch 6 or read under the corrected rules in batch 7.
6. The test that guards payment records now lists Carbon's five figures and Blair's one, and checks that Carbon's name no company and are marked as tied by inference.
7. Leads L-069 and L-071 are answered and marked resolved. L-072, L-073 and L-074 are narrower. New: L-075. Review: `eval/results/2026-12-29-batch9.md`.
8. The site shows each purchase's and step's notes on its card. Before this they were only in the database, so a reader could not see that Carbon's $21,420 is a yearly price. Answered leads no longer appear as open questions.

## 2026-12-29: batch 10, four Pennsylvania places and Hudson County, New Jersey

Model: Claude Opus 5.6 (main session); discovery and extraction subagents on `sonnet`, the check on `opus`. Hayden asked for batch 10.

What was done:
1. Searched Perry, Berks and Delaware counties and Philadelphia, Pennsylvania, and Hudson County, New Jersey. Berks has no purchase to load: its map pages show Pictometry and Nearmap photos in use, with no approval or price.
2. Loaded eight purchases, 31 steps and 23 sources. Perry: $157,337.01 for 2025 to 2027 (one proposal received, $158,640), and an earlier flight in 2022. Delaware: $91,408 for reassessment photos (2017). Philadelphia: four Pictometry contracts from before 2016 to 2027. Hudson: Nearmap through resellers, $22,660 (2021) to $31,525.42 (2026).
3. Payment records: three payment totals from Philadelphia's contract lists ($480,720.89, $41,522 and $124,196) and two yearly spending figures from Perry's budgets ($52,446 and $1,100), marked as tied by inference.
4. Philadelphia's budget pages print "Actual Obligations". That is money committed, so it is recorded as a budget figure and never as a payment. A test checks this.
5. `tools/fetch.py` now hands a request to the system's `curl` when a site needs a newer secure connection than this Mac's Python can make. Perry and Delaware in Pennsylvania and Onondaga and Fulton in New York had looked unreachable for this reason only.
6. Eight New Jersey counties refuse AI tools or automated requests and are marked blocked: Atlantic, Mercer, Middlesex, Morris, Passaic, Salem, Somerset and Warren. Atlantic's older site is open and was not read.
7. The site told Pennsylvania visitors that no payment record had been found. That was wrong from batch 9 on. The note now names the places with spending records, and a test checks it.
8. Two builds of the same data could list contract terms and summary rows in a different order. They are now sorted; ten builds in a row matched.
9. New leads L-076 to L-080. L-066 is narrower. Review: `eval/results/2026-12-29-batch10.md`.
