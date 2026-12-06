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
- Albany County Resolution 80 of 2021: $41,000 ITS ceiling; Bethlehem up to $9,700, City of Albany up to $5,950; budget amendment $15,650.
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
