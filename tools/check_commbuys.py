"""Weekly check of COMMBUYS (Massachusetts) and NJSTART (New Jersey), two public bid sites on the same software,
for imagery bids.

The site's public list of open bids is read page by page, as a visitor clicking "next" would, without a
login. The list gives each bid's title, agency and opening date and no longer description, so a bid is
kept only when its title uses the project's imagery words. A bid with a vague title would be missed.

The run saves every kept bid to data/snapshots/<board>-<date>.json with the number of open bids read,
appends bids not seen before to data/watch/<board>-seen.csv, and prints them. With --report, new bids are
written to a markdown file (the GitHub Action turns that into an issue). Nothing here changes the database.

Run: python tools/check_commbuys.py [--board commbuys|njstart] [--report new.md]
"""
import argparse, csv, datetime as dt, html, http.cookiejar, json, os, re, time, urllib.parse, urllib.request

from check_contract_reporter import LIKELY, ROOT, UA

SITES = {"commbuys": ("COMMBUYS", "https://www.commbuys.com"), "njstart": ("NJSTART", "https://www.njstart.gov")}
LIST = "/bso/view/search/external/advancedSearchBid.xhtml?openBids=true"
TABLE, FORM = "bidSearchResultsForm:bidResultId", "bidSearchResultsForm"
COLS = ["bid_id", "first_seen", "agency", "title", "opens"]
MOST = 100  # pages; the list had 33 on 2026-12-23


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()


def parse(text, site=SITES["commbuys"][1]):
    """Bids in a piece of the results table. The buyer's name (sixth column) is left out."""
    bids = []
    for row in re.findall(r'(?s)<tr data-ri=.*?</tr>', text):
        c = [clean(x) for x in re.findall(r"(?s)<td[^>]*>(.*?)</td>", row)]
        if len(c) < 8:
            raise ValueError(f"unexpected row with {len(c)} columns")
        when = re.match(r"(\d\d)/(\d\d)/(\d{4})", c[8] if site == SITES["njstart"][1] else c[7])  # NJSTART puts the posting date first
        bids.append({"bid_id": c[0], "agency": c[2], "title": c[6],
                     "opens": f"{when[3]}-{when[1]}-{when[2]}" if when else None,
                     "url": f"{site}/bso/external/bidDetail.sda?docId={urllib.parse.quote(c[0])}&external=true"})
    return bids


def is_imagery(bid):
    """Orthopedic devices and police speed guns also match the shared words, so they are taken out first."""
    title = re.sub(r"ortho(paedic|pedic|tic|dontic|don)\w*", " ", bid["title"], flags=re.I)
    if re.search(r"radar", title, re.I):
        title = re.sub(r"lidar", " ", title, flags=re.I)
    return bool(LIKELY.search(title))


def read_open_bids(site):
    web = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def call(data=None):
        head = {"User-Agent": UA}
        if data:
            head.update({"Faces-Request": "partial/ajax", "X-Requested-With": "XMLHttpRequest"})
        req = urllib.request.Request(site + LIST, headers=head, data=urllib.parse.urlencode(data).encode() if data else None)
        with web.open(req, timeout=60) as r:
            return r.read().decode("utf-8", errors="ignore")

    page = call()
    total = int(re.search(r"rowCount:(\d+)", page)[1])
    form = page[page.index(f'<form id="{FORM}"'):]
    token = re.search(r'name="_csrf"[^>]*value="([^"]*)"', form)[1]
    view = html.unescape(re.search(r'name="javax\.faces\.ViewState"[^>]*value="([^"]*)"', form)[1])
    bids = parse(page, site)
    size = len(bids)
    while len(bids) < total and len(bids) // size < MOST:
        time.sleep(1)  # be gentle with a state site
        got = call({"javax.faces.partial.ajax": "true", "javax.faces.source": TABLE, "javax.faces.partial.execute": TABLE,
                    "javax.faces.partial.render": TABLE, TABLE: TABLE, TABLE + "_pagination": "true", TABLE + "_first": len(bids),
                    TABLE + "_rows": size, TABLE + "_skipChildren": "true", TABLE + "_encodeFeature": "true",
                    FORM: FORM, "_csrf": token, "javax.faces.ViewState": view})
        new = parse(got, site)
        if not new:
            break
        bids += new
    return total, bids


def run(board="commbuys", report=None):
    name, site = SITES[board]
    seen_path = os.path.join(ROOT, "data", "watch", f"{board}-seen.csv")
    today = dt.date.today().isoformat()
    total, bids = read_open_bids(site)
    ids = {b["bid_id"] for b in bids}
    # A bid can be posted or closed while the pages are being read, so a gap of a few is normal.
    if len(ids) < total * 0.98:
        raise SystemExit(f"{name}: read {len(ids)} of {total} open bids, so the check is not complete")
    kept = sorted({b["bid_id"]: b for b in bids if is_imagery(b)}.values(), key=lambda b: b["bid_id"])
    with open(os.path.join(ROOT, "data", "snapshots", f"{board}-{today}.json"), "w") as f:
        json.dump({"checked": today, "list": site + LIST, "open_bids_listed": total, "open_bids_read": len(ids), "imagery_bids": kept}, f, indent=1)
    seen = set()
    if os.path.exists(seen_path):
        with open(seen_path, newline="") as f:
            seen = {r["bid_id"] for r in csv.DictReader(f)}
    new = [b for b in kept if b["bid_id"] not in seen]
    first = not os.path.exists(seen_path)
    os.makedirs(os.path.dirname(seen_path), exist_ok=True)
    with open(seen_path, "a", newline="") as f:
        w = csv.DictWriter(f, COLS, extrasaction="ignore")
        if first:
            w.writeheader()
        w.writerows(dict(b, first_seen=today) for b in new)
    print(f"{name}: {len(ids)} of {total} open bids read, {len(kept)} about imagery, {len(new)} new")
    for b in new:
        print(f"  {b['bid_id']} | {b['agency']} | {b['title']} | opens {b['opens']}")
    if report and new:
        with open(report, "w") as f:
            f.write(f"New open bids on {name} whose titles mention imagery work. Check each one before adding it to the database.\n\n")
            f.writelines(f"- [{b['title']}]({b['url']}), {b['agency']}, opens {b['opens'] or 'date not given'}\n" for b in new)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--board", choices=SITES, default="commbuys")
    a.add_argument("--report")
    args = a.parse_args()
    run(args.board, args.report)
