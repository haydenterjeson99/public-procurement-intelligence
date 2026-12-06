"""Weekly check of the NYS Contract Reporter for imagery bids.

The Contract Reporter's ad list is public (ad details need a free login, which this does not use).
Closed ads stay listed for only about two months, so a bid missed for longer is lost from this source.

For each search term, open and closed ads are read from the public list. The run:
- saves every hit to data/snapshots/nyscr-<date>.json (dated, never overwritten);
- appends ads not seen before to data/watch/nyscr-seen.csv (append-only, with first_seen);
- prints new ads whose title looks like imagery work, and writes them to the file named by
  --report (the GitHub Action turns that into an issue so Hayden gets an email).

Nothing here changes the database. A person (or Claude) checks a new ad and adds it to
data/verified/ with a quote, as for any other source.

Run: .venv/bin/python tools/check_contract_reporter.py [--report new.md]
"""
import argparse, csv, datetime as dt, html, json, os, re, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "ppi-research/0.1 (Claude Code)"
SEARCH = "https://www.nyscr.ny.gov/Ads/Search?Skip={skip}&Status={status}&Keyword={kw}&DateFilter=All&Top=50&Sort=-DateIssued"
# The vocabulary in docs/pilot.md, as Contract Reporter keywords.
TERMS = ["orthoimagery", "orthophoto", "orthophotography", "imagery", "aerial", "lidar", "planimetric",
         "photogrammetry", "pictometry", "eagleview", "oblique", "change detection", "geospatial"]
# A title that matches this is flagged as likely imagery work; other hits are kept but not flagged.
LIKELY = re.compile(r"ortho|imagery|aerial (photo|survey|mapping|data)|lidar|planimetric|photogramm|pictometry|"
                    r"eagleview|oblique|change detection|geospatial data", re.I)
FIELDS = ["CR#", "Title", "Agency", "Division", "Issue date", "Due date", "Location", "Category", "Ad type", "Note"]
SEEN = os.path.join(ROOT, "data", "watch", "nyscr-seen.csv")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read().decode("utf-8", errors="ignore")


def parse(page):
    ads = []
    for chunk in page.split('data-ad-id="')[1:]:
        text = html.unescape(re.sub(r"\s+", " ", re.sub(r"(?s)<[^>]+>", " ", chunk.split("opp-list-item")[0])))
        text = text.split("Log in or sign up")[0]
        ad = {}
        labels = "|".join(re.escape(f) for f in FIELDS)
        for m in re.finditer(rf"({labels}): (.*?)(?= (?:{labels}):|$)", text):
            ad[m.group(1)] = m.group(2).strip()
        if ad.get("CR#"):
            ads.append(ad)
    return ads


def us_date(s):
    try:
        return dt.datetime.strptime(s, "%m/%d/%Y").date().isoformat()
    except (TypeError, ValueError):
        return None


def run(report=None):
    today = dt.date.today().isoformat()
    hits, searches = {}, []
    for status in ("Open", "Closed"):
        for term in TERMS:
            url = SEARCH.format(skip=0, status=status, kw=urllib.parse.quote(term))
            ads = parse(fetch(url))
            searches.append({"status": status, "term": term, "url": url, "results": len(ads)})
            for ad in ads:
                rec = hits.setdefault(ad["CR#"], {
                    "cr": ad["CR#"], "title": ad.get("Title"), "agency": ad.get("Agency"), "division": ad.get("Division"),
                    "issued": us_date(ad.get("Issue date")), "due": us_date(ad.get("Due date")),
                    "location": ad.get("Location"), "category": ad.get("Category"), "status": status,
                    "likely_imagery": bool(LIKELY.search(ad.get("Title") or "")), "terms": []})
                rec["terms"].append(term)
            time.sleep(1)  # be gentle with a state site

    os.makedirs(os.path.dirname(SEEN), exist_ok=True)
    snap = os.path.join(ROOT, "data", "snapshots", f"nyscr-{today}.json")
    with open(snap, "w") as f:
        json.dump({"checked": today, "source": "https://www.nyscr.ny.gov/Ads/Search", "user_agent": UA,
                   "searches": searches, "ads": sorted(hits.values(), key=lambda a: a["cr"])}, f, indent=1)

    seen = set()
    if os.path.exists(SEEN):
        with open(SEEN, newline="") as f:
            seen = {r["cr"] for r in csv.DictReader(f)}
    new = [a for cr, a in sorted(hits.items()) if cr not in seen]
    with open(SEEN, "a", newline="") as f:
        w = csv.writer(f)
        if not seen:
            w.writerow(["cr", "first_seen", "status_when_seen", "likely_imagery", "agency", "title", "issued", "due"])
        for a in new:
            w.writerow([a["cr"], today, a["status"], a["likely_imagery"], a["agency"], a["title"], a["issued"], a["due"]])

    flagged = [a for a in new if a["likely_imagery"]]
    print(f"{len(searches)} searches, {len(hits)} ads matched, {len(new)} not seen before, {len(flagged)} look like imagery")
    for a in flagged:
        print(f"  CR# {a['cr']} {a['status']}: {a['agency']}: {a['title']} (issued {a['issued']}, due {a['due']})")
    if report and flagged:
        lines = [f"The weekly Contract Reporter check on {today} found {len(flagged)} new ad(s) that look like imagery work.", ""]
        for a in flagged:
            lines.append(f"- CR# {a['cr']} ({a['status'].lower()}): {a['agency']}: {a['title']}. Issued {a['issued']}, due {a['due']}. "
                         f"https://www.nyscr.ny.gov/Ads/Search?Keyword={a['cr']}")
        lines += ["", f"All hits: data/snapshots/nyscr-{today}.json. Nothing has been added to the database yet."]
        with open(report, "w") as f:
            f.write("\n".join(lines) + "\n")
    return new, flagged


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", help="write new likely-imagery ads to this markdown file")
    a = ap.parse_args()
    try:
        run(a.report)
    except OSError as e:
        print("Contract Reporter check failed:", e, file=sys.stderr)
        sys.exit(1)
