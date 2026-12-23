"""Weekly check of CTsource, Connecticut's public bid board, for imagery bids.

The board lists bids from state agencies and from the towns, cities and councils that post there, closed
ones included, so one search also finds past bids. It is read through the same public search the bid
board page uses, without a login. The search is loose ("lidar" also returns "library"), so a bid is kept
only when its title or description uses the project's imagery words.

The run saves every kept bid to data/snapshots/ctsource-<date>.json, appends bids not seen before to
data/watch/ctsource-seen.csv, and prints them. With --report, new bids that are still open are written to
a markdown file (the GitHub Action turns that into an issue). Nothing here changes the database.

Run: python tools/check_ctsource.py [--report new.md]
"""
import argparse, csv, datetime as dt, html, json, os, re, sys, time, urllib.parse, urllib.request

from check_contract_reporter import LIKELY, ROOT, TERMS, UA

BOARD = "https://portal.ct.gov/DAS/CTSource/BidBoard"
SEARCH = "https://webprocure.proactiscloud.com/wp-full-text-search/search/sols?customerid=51&q={q}&from={start}&sort=r&f=&oids="
SEEN = os.path.join(ROOT, "data", "watch", "ctsource-seen.csv")
COLS = ["bid_id", "first_seen", "open_when_seen", "agency", "number", "title", "issued", "due"]
PAGE, PAGES = 10, 5  # the search returns ten bids at a time, best match first


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def day(ms):
    return dt.datetime.fromtimestamp(ms / 1000, dt.timezone.utc).date().isoformat() if ms else None


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def no_contacts(s):
    """Staff emails and phone numbers are dropped: the snapshot is public and only the bid matters."""
    return re.sub(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b", "[phone]", re.sub(r"\S+@\S+\.\w+", "[email]", s))


def slim(rec):
    """The few fields worth keeping. The board's own records also hold staff names and logins, which are left out."""
    return {"bid_id": str(rec["bidid"]), "number": rec.get("bidNumber"), "title": clean(rec.get("title")),
            "agency": ((rec.get("creatorOrg") or {}).get("name") or "").strip(), "issued": day(rec.get("startDate")),
            "due": day(rec.get("openDate")), "description": no_contacts(clean(rec.get("description")))[:1500]}


def is_imagery(bid):
    return bool(LIKELY.search(f"{bid['title']} {bid['description']}"))


def run(report=None):
    today = dt.date.today().isoformat()
    kept, searches = {}, []
    for term in TERMS:
        for page in range(PAGES):
            url = SEARCH.format(q=urllib.parse.quote(f'"{term}"'), start=page * PAGE)
            got = fetch(url)
            hits = [b for b in map(slim, got.get("records") or []) if is_imagery(b)]
            searches.append({"term": term, "start": page * PAGE, "url": url, "returned": len(got.get("records") or []), "kept": len(hits)})
            for b in hits:
                kept.setdefault(b["bid_id"], dict(b, terms=[]))["terms"].append(term)
            time.sleep(1)  # be gentle with a state site
            if len(got.get("records") or []) < PAGE:
                break
    with open(os.path.join(ROOT, "data", "snapshots", f"ctsource-{today}.json"), "w") as f:
        json.dump({"checked": today, "source": BOARD, "user_agent": UA, "searches": searches,
                   "bids": sorted(kept.values(), key=lambda b: int(b["bid_id"]))}, f, indent=1)

    seen = set()
    if os.path.exists(SEEN):
        with open(SEEN, newline="") as f:
            seen = {r["bid_id"] for r in csv.DictReader(f)}
    new = [dict(b, first_seen=today, open_when_seen=bool(b["due"] and b["due"] >= today))
           for i, b in sorted(kept.items(), key=lambda kv: int(kv[0])) if i not in seen]
    with open(SEEN, "a", newline="") as f:
        w = csv.DictWriter(f, COLS, extrasaction="ignore")
        if not seen:
            w.writeheader()
        w.writerows(new)

    still_open = [b for b in new if b["open_when_seen"]]
    print(f"{len(searches)} searches, {len(kept)} bids use imagery words, {len(new)} not seen before, {len(still_open)} still open")
    for b in new:
        print(f"  {b['bid_id']} {'OPEN' if b['open_when_seen'] else 'closed'}: {b['agency']}: {b['title']} (issued {b['issued']}, due {b['due']})")
    if report and still_open:
        lines = [f"The weekly CTsource check on {today} found {len(still_open)} new open bid(s) in Connecticut that mention imagery work.", ""]
        lines += [f"- {b['agency']}: {b['title']} ({b['number']}). Issued {b['issued']}, due {b['due']}. {BOARD}" for b in still_open]
        lines += ["", f"All kept bids: data/snapshots/ctsource-{today}.json. Nothing has been added to the database yet."]
        with open(report, "w") as f:
            f.write("\n".join(lines) + "\n")
    return new, still_open


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", help="write new open imagery bids to this markdown file")
    a = ap.parse_args()
    try:
        run(a.report)
    except (OSError, ValueError) as e:
        print("CTsource check failed:", e, file=sys.stderr)
        sys.exit(1)
