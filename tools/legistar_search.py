"""Search a Legistar client's matters by title substring through the public Legistar Web API.

Usage: python tools/legistar_search.py <client> <term> [<term> ...]
Prints one line per matter: id, file number, intro date, status, title.
"""
import json, sys, time, urllib.parse, urllib.request

UA = "ppi-research/0.1 (Claude Code)"

def search(client, term):
    q = urllib.parse.quote(f"substringof('{term}',MatterTitle)")
    url = f"https://webapi.legistar.com/v1/{client}/matters?$filter={q}&$top=1000"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        return url, json.load(r)

if __name__ == "__main__":
    client, terms = sys.argv[1], sys.argv[2:]
    seen = set()
    for t in terms:
        url, rows = search(client, t)
        print(f"# {t!r}: {len(rows)} matters  ({url})")
        for m in rows:
            if m["MatterId"] in seen:
                continue
            seen.add(m["MatterId"])
            print(m["MatterId"], m["MatterFile"], (m.get("MatterIntroDate") or "")[:10],
                  m.get("MatterStatusName"), "|", m["MatterTitle"][:220])
        time.sleep(1)
