"""Check that every source URL in registry/sources.csv still answers.

Skips sources whose robots.txt blocks automated access (robots_txt column starts with BLOCKS).
Run: .venv/bin/python tools/check_links.py
"""
import csv, os, time, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "ppi-research/0.1 (Claude Code)"

with open(os.path.join(ROOT, "registry", "sources.csv"), newline="") as f:
    rows = list(csv.DictReader(f))
seen = set()
for r in rows:
    url = r["url"]
    if r["robots_txt"].upper().startswith("BLOCKS"):
        print(f"skip  {r['source_id']}  robots.txt blocks automated access")
        continue
    if url in seen:
        continue
    seen.add(url)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=30) as resp:
            status = str(resp.status)
    except urllib.error.HTTPError as e:
        status = str(e.code)
    except Exception as e:  # network errors, TLS resets
        status = type(e).__name__
    print(f"{status:5s} {r['source_id']}  {url}")
    time.sleep(1)
