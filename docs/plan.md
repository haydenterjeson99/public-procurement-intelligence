# Public Procurement Intelligence

Following public money in New York, starting with geospatial imagery.

Copied 2026-12-06 from the Google Doc 1W_ZP1dyASiOkY94RYN0yAe1TJVTjGMA42qzOFvkgtso. The Google Doc is the original; update this copy when it changes.

## What I want to build

I want someone to click on their community and see what its government is buying, who won the work, and where the number came from. I also want a company considering a bid to see which agencies buy its products, what comparable projects cost, and what opportunities are coming up. Both users should be able to open the same public record and check the answer.

My first goal is to learn how to research this efficiently. I'll use New York as the test case for finding sources, writing prompts, dividing work among agents, and deciding which model earns its cost. I want to document what I learn as I go.

## Project plan

### 1. Prove the research method

Start with New York geospatial imagery. Include aerial imagery, orthophotography, and imagery acquisition or processing. Include oblique imagery, planimetric mapping, and assessor change-detection subscriptions. Counties often buy these for their assessors, and the records may name only the vendor, such as EagleView or Pictometry. Track adjacent work such as lidar separately when the scope or pricing differs. Select one county and two municipalities with different publishing systems. Record why they were selected and which jurisdictions still need investigation.

Follow one procurement from a bid notice or meeting agenda through approval, award, signed contract, and payment where available. Search backward from vendor names, bid titles, dates, and solicitation IDs. Use local purchasing portals, board packets, minutes, budgets, and contracts as primary sources. Confirm early how much county imagery runs through New York's statewide orthoimagery program, where counties can pay to upgrade resolution. If that is most of it, the spending will appear in state records: OGS centralized contracts and the Comptroller's Open Book New York, which has state contracts and payments. Treat New York City as its own case, with Checkbook NYC as a source. Use SAM.gov and USAspending as leads for federal activity with a documented New York connection.

Decide early whether to file Freedom of Information Law (FOIL) requests. Many contracts and most local payment records are only available that way. FOIL is free but slow, so log each request and response as a source with its own dates. Follow each portal's terms of use and robots.txt, and record any source that forbids automated access.

### 2. Build a warehouse people can verify

Give each buyer, vendor, project, procurement event, and source document a stable identifier. Record the original URL, date checked, and page or passage supporting each published fact. Keep estimates, appropriations, award ceilings, amendments, and actual payments distinct. Expect most payment records to come from state data, because few local governments publish payments. Track the purchasing government separately from the area receiving the work. Document gaps, conflicting figures, and unsuccessful searches.

Version the schema, source registry, prompts, agent responsibilities, tests, and small reproducible snapshots in GitHub. Start with a locally queryable warehouse and export compact files for the website. As volume grows, publish larger snapshots as release assets or in an appropriate free data store with a version manifest in Git.

### 3. Make the New York map useful

The opening view is a county map. Selecting a county reveals its local boundaries. Selecting a town, city, or village opens a breakdown by buyer, vendor, product, date, and procurement stage. Use the civil boundaries from the NYS GIS Clearinghouse and record their vintage. Handle overlapping boundaries and countywide purchases explicitly. Villages lie inside towns, so a village purchase also falls inside its town's area. Show the difference between a verified amount and a jurisdiction that has yet to be researched.

Give awarded work and upcoming opportunities separate views. For each open solicitation, show the issuing agency, requested product, deadline, status, and last check. Label planning signals from budgets or minutes as preliminary. For comparable imagery awards, show survey area, deliverables, total price, and unit price only when the source supports both the cost and the area.

### 4. Establish coverage before expanding

Expand across New York in batches. Maintain a coverage table by jurisdiction, source type, date range, last successful check, and known gaps. Publish counts of sources reviewed, verified records, unresolved leads, and stale feeds. Once the research pipeline and map work across different local systems, repeat the geospatial workflow in other states. Broader spending categories come after national geospatial expansion.

### 5. Publish the learning process

Keep the research-agent design public so others can reproduce and improve it. Use the README as a dated first-person journal, which I write myself. Claude keeps a factual run log and drafts notes for me to work from. Each entry should say what I tried, what the sources showed, what failed, and what I'll change next. Publish the prompts and evaluation criteria alongside the results. Keep credentials and private source material out of the repository. I have worked for an imagery vendor, and nothing I know from that job that is not public goes into the data, the prompts, or the choice of what to research. Choose a code license and a separate data license before the first public release.

## Implementation prompt for Claude

You are my research engineering partner. Start implementing an open-source public procurement intelligence project. The first question is simple: what are New York public agencies buying in geospatial imagery, from whom, for how much, and what are they seeking next? Work in three sessions and stop at the end of each for my review. Session 1 traces one real procurement end to end and builds the source registry. Session 2 builds the schema, pipeline, and research roles around what that trace found. Session 3 builds the map. Do only the current session's part. Use freely accessible official records and a stack that can run locally without paid subscriptions.

### Session 1: start with the smallest real investigation

Inspect the current repo, conventions, and available tools. Summarize what already exists. If no project exists, initialize a local project. Select one New York county and two municipalities within it using source availability and diversity as criteria. Before choosing, check how much county imagery runs through the state orthoimagery program and state contracts, and include state and New York City sources where they cover the pilot area. Declare the pilot's date range, imagery vocabulary, and exclusions. Treat these choices as reversible defaults. Record the actual search date.

Locate official procurement pages, agendas, board packets, minutes, contracts, and budget documents. Search by phrases such as aerial imagery, orthophotography, aerial survey, oblique imagery, planimetric, and change detection, plus vendor names such as EagleView and Pictometry, then follow names, bid numbers, dates, and vendors. Track useful search strings and dead ends. Use federal records as supplementary leads and label the funding level. Start with one real lead and try to trace its history across documents. Keep a lead unresolved if you cannot verify it. Use only public records, and nothing I know from previous jobs that is not public. Log records that seem available only through FOIL as leads, and ask me before filing a request. Follow each site's terms of use and robots.txt.

### Session 2: test how research should be divided

Implement four explicit roles. Discovery finds official sources and logs queries. Extraction proposes structured facts with exact supporting passages. Verification reopens sources and checks identity, amounts, dates, and procurement stage. Integration deduplicates events, resolves jurisdictions, and publishes verified fields. Write a reusable prompt and input/output contract for each role. Run the roles sequentially if separate agents are unavailable.

Compare a single-pass baseline with the staged workflow on the same set of 10 to 15 documents that I label by hand before the run. [Changed 2026-12-06: no hand labels. Runs are scored by automatic checks against the documents and a model-made reference key; see eval/README.md.] Assign a named model to each role, for example Haiku for discovery and Opus for verification, and run each role as a subagent on that model so usage can be measured per role. Record source discovery yield, correct extractions, unsupported claims, elapsed time, and model usage or cost if available. Record model names and settings. Explain which task each model handled well, including examples of failures. Report any comparison you cannot run as an open experiment.

### Session 2: implement the data pipeline

Default to Python, DuckDB, and Parquet unless the repo already has a suitable stack. Build a source registry, retrieval log, and tables for jurisdictions, buyers, vendors, projects, events, evidence, and coverage. Maintain stable IDs, retrieval timestamps, document fingerprints, field-level citations, and original values. Store extraction candidates separately from verified facts. Support HTML and PDF for the initial sources and flag scans that require OCR.

Represent planned, solicited, awarded, contracted, amended, and paid events independently. Store event dates, amount type, currency, deadline, source status, and last check. Keep vendors and prime contractors in their evidenced roles. Do not infer a payment from an award. Calculate an imagery unit price only when the documented price covers the documented area. Preserve original units and explain any conversion. Make repeated imports safe and retain revisions when a source changes.

### Session 3: build one complete path through the site

Create a local interactive New York map using documented public boundaries, starting with the NYS civil boundaries from the state GIS Clearinghouse. Record their vintage. Show villages inside their towns. Support county selection, municipal drilldown, and a detail panel with real records and working source links. Display the purchaser and service area separately. Provide an accessible table alternative. Give uncovered jurisdictions a clear coverage label. Start with separate views for awards and upcoming opportunities. Only mark a bid open when supported by a dated official source. Include a last-checked date.

Add summary queries for award counts and values by buyer, vendor, and product, plus comparable unit prices and upcoming deadlines. Count each award once even when it appears in a notice, minutes, and contract. Use clear labels for small samples. Where data is missing, show the gap and the next source to check.

### Every session: verify, document, and hand back

Run the pipeline twice and confirm stable counts. Test duplicate documents, amendments, missing amounts, overlapping geographies, and a solicitation that has closed. Spot-check displayed values and links against the original passages. Confirm the county-to-municipality drilldown and the empty state for a jurisdiction with no reviewed sources. Keep synthetic test fixtures out of published results.

By the end of session 3, deliver runnable code, a source registry, schema, verified sample data where available, map, query examples, role prompts, and evaluation results. In the README, include setup and refresh commands, a data dictionary link, coverage notes, and a factual run log entry, and draft notes I can use to write my dated journal entry. Distinguish completed work from proposed work. End each session's response with commands to reproduce the work so far, the records you verified, gaps you encountered, and the next three implementation steps. If network access prevents verification, finish the local pipeline and tests and identify the exact sources that still need checking.
