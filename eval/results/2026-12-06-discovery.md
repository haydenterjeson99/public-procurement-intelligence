# Discovery role test, 2026-12-06

First run of the Discovery role (`prompts/discovery.md`) as its own agent, on a county not researched before. Run files: `eval/runs/2026-12-06-discovery/`.

Setup: Chemung County. Subagent on the `sonnet` alias, general-purpose type, told to stop near 40 searches or 25 minutes. It did not see `data/verified/` or the reference key. 106,935 tokens, 31 tool calls, about 7 minutes.

| Measure | Result |
|---|---|
| Searches and fetches logged | 34 |
| Useful official sources (yes) | 2 (one was the Open Book snapshot it was given) |
| Partly useful | 12 (8 are scanned budgets with no text layer) |
| Yield, yes only | 0.06 per search (0.04 without the given snapshot) |
| New purchases found | 0 beyond the three Open Book agreements |
| Sites blocked by robots.txt | 1 (CivicClerk portal, where the legislature posts agendas and resolutions) |

What it found: gis.ny.gov shows Chemung flown in 2018, 2022 and 2025, which lines up with Open Book agreements X000549, X000736 and X000940. No EagleView, Pictometry, planimetric, change detection or lidar record.

What went wrong: two requests went to the CivicClerk API host before its own robots.txt was read (the agent had read the portal host's). Nothing from them was used. The agent logged this itself.

What it suggests:
1. On a county that publishes through a portal that blocks AI agents and posts scanned budgets, the Discovery role mostly confirms what Open Book already says. Yield depends more on the county's publishing system than on the model.
2. OCR for scanned budgets (already on the proposed list) is the step that would turn 8 partial sources into searchable ones.
3. The prompt should say to read robots.txt on every host, including API subdomains. Updated in `prompts/discovery.md`.
