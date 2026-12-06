# Publishing the map

Live at https://public-procurement-intelligence.pages.dev since 2026-12-06.

The site is the `site/` folder: plain files, no build step. It is hosted on Cloudflare Pages (free plan, no card) from this private GitHub repo, so the code stays private and the map is public.

Settings in Cloudflare (Workers & Pages, project `public-procurement-intelligence`):
- Git repository: haydenterjeson99/public-procurement-intelligence, production branch `main`
- Framework preset: None. Build command: empty. Build output directory: `site`

Every push to `main` republishes the site within a minute or two. Rebuild the data first (`.venv/bin/python pipeline/build.py`), which rewrites `site/data/`, then commit and push.

GitHub access: Hayden approved the "Cloudflare Workers and Pages" GitHub app on 2026-12-06. Its repository access is set to this one repo only (GitHub Settings, Applications, Cloudflare Workers and Pages, Configure). A new Cloudflare Pages project in another repo needs that repo added there.

Licenses: MIT for code (`LICENSE`), CC BY 4.0 for compiled data (`LICENSE-DATA.md`).

Known issue at launch: the Albany County Legistar links were down on 2026-12-06 (a Granicus outage). Run `.venv/bin/python tools/check_links.py` after it recovers.
