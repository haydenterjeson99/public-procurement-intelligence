"""Check which county websites allow automated reading, before a batch is picked.

Reads registry/county-sites.csv (jurisdiction, site), asks tools/fetch.py for each site's robots.txt
answer, then requests the home page once where that is allowed (some sites allow it in robots.txt and
still refuse scripts). Writes site_access, home_page and date_checked back to the same file.
A guessed domain that does not answer is reported as unreachable, not as a refusal.

Usage: .venv/bin/python tools/check_access.py [--only "Broome County"] [--run <dir>]
"""
import argparse, csv, datetime as dt, os, sys, urllib.error
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import fetch  # noqa: E402

PATH = os.path.join(ROOT, "registry", "county-sites.csv")
COLS = ["jurisdiction", "site", "site_access", "home_page", "date_checked"]


def check(row, base):
    run = os.path.join(base, row["jurisdiction"].lower().replace(" ", "-").replace(".", ""))
    ok, reason, _ = fetch.robots(row["site"], run)
    row["site_access"] = ("allowed" if ok else "unreachable" if "could not be read" in reason else "blocked") + ": " + reason
    row["home_page"] = ""
    if ok:
        try:
            with fetch.open_checked(row["site"], run, 30) as r:
                body = r.read(400000).decode("utf-8", errors="ignore")
                title = body.lower().partition("<title")[2].partition(">")[2].partition("<")[0]
                row["home_page"] = f"{r.status} {r.geturl()} | {' '.join(title.split())[:80]}"
        except fetch.RobotsRefused as e:
            row["site_access"] = f"blocked: {e}"
        except urllib.error.HTTPError as e:
            row["home_page"] = f"refused ({e.code})"
        except OSError as e:
            row["home_page"] = f"failed ({e})"
    row["date_checked"] = dt.date.today().isoformat()
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--run", default=os.path.join(ROOT, "data", "raw", "access"))
    a = ap.parse_args()
    with open(PATH, newline="") as f:
        rows = list(csv.DictReader(f))
    todo = [r for r in rows if not a.only or r["jurisdiction"] == a.only]
    with ThreadPoolExecutor(8) as ex:
        list(ex.map(lambda r: check(r, a.run), todo))
    with open(PATH, "w", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(rows)
    for r in todo:
        print(r["jurisdiction"], "|", r["site"], "|", r["site_access"], "|", r["home_page"])


if __name__ == "__main__":
    main()
