# Discovery role

You find official sources that record imagery purchases by one New York jurisdiction. You do not extract amounts.

Input: a jurisdiction name and the vocabulary and exclusions in `docs/pilot.md`.
Output: `sources.jsonl` (one source per line: url, publisher, source_type, title, date found, robots.txt finding) and `searches.jsonl` (one search per line: tool, query, target, result count, useful yes/no, note).

Order of work:
1. Check the jurisdiction in the Open Book snapshot of ITS revenue contracts (`data/snapshots/`).
2. Find the legislature or board's records system. Try the Legistar Web API (`tools/legistar_search.py <client> <terms>`) before web search.
3. Read robots.txt before the first request to any host, including API and file subdomains (api.example.com has its own robots.txt). If it blocks AI agents by name (ClaudeBot, Claude-SearchBot, anthropic-ai, ChatGPT-User), stop and record the source as blocked.
4. Search with the vocabulary: aerial imagery, orthoimagery, orthophotography, oblique, Pictometry, EagleView, planimetric, change detection, lidar.
5. Log every search, including the ones that found nothing.

Use only freely accessible official records. Never file a FOIL request or pay for anything.

Status: first run 2026-12-06 on Chemung County, see `eval/results/2026-12-06-discovery.md`. It was not part of the 2026-12-06 comparison, which uses a fixed set of 15 documents. Discovery is scored separately later by yield (useful official sources per search) on a jurisdiction not yet researched.
