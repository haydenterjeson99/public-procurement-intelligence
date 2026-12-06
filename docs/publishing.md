# Publishing the map (prepared, not done)

The site is the `site/` folder: plain files, no build step, so any free static host works.

Plan: Cloudflare Pages, free plan. It can publish from this private GitHub repo, so the code can stay private while the map is public. No card is needed for the free plan.

Waiting on Hayden:
1. Licenses. CLAUDE.md keeps the repo private until a code license and a data license are chosen. Suggested: MIT for the code, CC BY 4.0 for the compiled data (the underlying records are public).
2. A Cloudflare account. Creating it needs Hayden's email and password, so he signs up (or signs in) in Chrome himself.

Then Claude does the rest in Chrome: connect the GitHub repo, set the output folder to `site`, no build command, deploy from `main`. Each push to `main` updates the site.

Before going live: the Albany County Legistar links were down on 2026-12-06 (a Granicus outage); run `.venv/bin/python tools/check_links.py` first.
