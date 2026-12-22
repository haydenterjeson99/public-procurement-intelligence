import json, os, urllib.parse
R = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(R, "../../../.."))
rows = [json.loads(l) for l in open(os.path.join(R, "searches.jsonl"))]
S = {
 "5ace43f08ae95d14": ("resolution", "Legislature minutes 2024-01-23", "Res. AD-002-24: EagleView sole source, flight, training, maintenance and support not to exceed $76,000 a year", "yes"),
 "9dea0b02d5613f8b": ("committee agenda", "Administration Committee agenda 2024-01-16", "Request form (dated 2024-01-02) and draft resolution: EagleView sole source, not to exceed $76,000 per year", "yes"),
 "db33c4abcd111216": ("minutes", "Legislature minutes 2017-08-01", "Closes capital projects, including H598 Pictometry; no amount for H598 alone", "partial"),
 "8d25b8759eb35694": ("budget", "2025 Adopted Budget, Book 1", "Real Property Tax Services A.09.1355 contractual expense 74500.01: 3,000 (2023 actual), 100,084 (2024 adopted and amended), 93,909 (2025); vendor not named", "partial"),
}
out, seen = [], set()
for r in rows:
    if r.get("tool") != "fetch" or not r.get("saved") or r["url"] in seen:
        continue
    seen.add(r["url"])
    key = r.get("sha256_16")
    text = r.get("text")
    name = urllib.parse.unquote(r["url"].rsplit("/", 1)[-1])
    kind = "budget" if "Budget" in r["url"] else "index page" if r["saved"].endswith((".html", ".php")) else "minutes"
    d = S.get(key, (kind, name, "Index page with links" if kind == "index page" else "No imagery term matched in the text", "no"))
    out.append({"url": r["url"], "publisher": "Niagara County", "source_type": d[0], "title": d[1], "date_found": "2026-12-21",
                "robots_txt": r.get("robots"), "saved": r["saved"], "text": text, "scan": bool(r.get("ocr") or r.get("scan")),
                "what_it_seems_to_contain": d[2], "useful": d[3]})
open(os.path.join(R, "sources.jsonl"), "w").write("".join(json.dumps(x) + "\n" for x in out))
f = [r for r in rows if r.get("tool") == "fetch"]
print("fetches", len(f), "searches", sum(r.get("tool") == "web search" for r in rows), "blocked", [r["url"] for r in rows if r.get("blocked")], "failed", [r["url"] for r in f if r.get("status") != 200 and not r.get("blocked")])
print("sources", len(out), "ocr", [x["title"] for x in out if x["scan"]])
for x in out:
    if x["text"] and os.path.getsize(os.path.join(ROOT, x["text"])) < 2000: print("thin", x["title"])
