"""Score one research batch and write its rows to eval/scorecard.csv (a rerun replaces them).

Reads, in eval/runs/<batch>/:
- <slug>/searches.jsonl, <slug>/sources.jsonl   (discovery, written through tools/fetch.py)
- docs.csv          doc_id,jurisdiction,path  (the documents given to extraction)
- extracted.json    Fact list from the single pass (prompts/baseline.md)
- checked.json      Fact list from the check (prompts/check.md)
- meta.json         {"date", "models": {role: model}, "prompt_versions": {role: v},
                     "tokens": {role or slug: n}, "minutes": {...},
                     "loaded": {jurisdiction: n}, "new_purchases": {jurisdiction: n}, "notes": {...}}

Code checks, with no model involved: every fact's passage must be in its document's text and its
amount in its passage (unsupported otherwise); every fetch must come after a robots.txt read for
its host (a rule break otherwise).

Usage: .venv/bin/python tools/score_batch.py eval/runs/<batch> [--dry-run]
"""
import argparse, csv, json, os, re, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import build as B  # noqa: E402

COLS = ["date", "batch", "jurisdiction", "role", "model", "prompt_version", "searches", "fetches", "blocked", "rule_breaks",
        "useful_sources", "yield", "scans", "facts_extracted", "unsupported", "corrected", "rejected", "facts_loaded",
        "new_purchases", "tokens", "minutes", "notes"]


def jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(l) for l in f if l.strip()]


def discovery_row(run, slug):
    log = jsonl(os.path.join(run, slug, "searches.jsonl"))
    src = jsonl(os.path.join(run, slug, "sources.jsonl"))
    robots_read, rule_breaks = set(), 0
    for e in log:
        host = urllib.parse.urlsplit(e.get("url") or "").netloc
        if e.get("tool") == "robots.txt":
            robots_read.add(host)
        elif e.get("tool") == "fetch" and not e.get("blocked") and host not in robots_read:
            rule_breaks += 1
    searches = sum(1 for e in log if e.get("tool") not in ("fetch", "robots.txt"))
    fetches = sum(1 for e in log if e.get("tool") == "fetch")
    blocked_hosts = {urllib.parse.urlsplit(e["url"]).netloc for e in log if e.get("blocked")}
    useful = sum(1 for s in src if str(s.get("useful")).lower() == "yes")
    total = searches + fetches
    return {"searches": searches, "fetches": fetches, "blocked": len(blocked_hosts), "rule_breaks": rule_breaks,
            "useful_sources": useful, "yield": round(useful / total, 2) if total else "",
            "scans": sum(1 for s in src if s.get("scan") in (True, "true", "yes"))}


def amount_in(amount, passage):
    a = float(amount)
    forms = {f"{a:,.2f}", f"{a:.2f}", f"{a:,.0f}", f"{a:.0f}"} if a == int(a) else {f"{a:,.2f}", f"{a:.2f}"}
    if a >= 1000 and a % 1000 == 0 and re.search(rf"(?<![\d,.])\$?{int(a / 1000):,}k\b", passage, re.I):  # "$125k"
        return True
    flat = passage.replace(" ", "")
    if a >= 1000 and a % 1000 == 0 and "inthousands" in flat.lower() and re.search(rf"\$({int(a / 1000):,}|{int(a / 1000)})(?![\d,.])", flat):
        return True
    return any(f.replace(" ", "") in flat for f in forms)


def fact_rows(run):
    docs = {r["doc_id"]: r for r in B.read_csv(os.path.join(run, "docs.csv"))} if os.path.exists(os.path.join(run, "docs.csv")) else {}
    texts = {}
    for d, r in docs.items():
        path = os.path.join(ROOT, r["path"])
        txt = path + ".txt" if os.path.exists(path + ".txt") else path
        try:
            texts[d] = B.norm(B.read_text(txt) if txt.endswith((".txt", ".html", ".json")) else B.extract_text(txt))
        except Exception:  # noqa: BLE001 - an unreadable file means its facts cannot be checked
            texts[d] = ""
    out = {}
    for name in ("extracted", "checked"):
        path = os.path.join(run, name + ".json")
        if not os.path.exists(path):
            continue
        for f in json.load(open(path)):
            j = docs.get(f.get("doc_id"), {}).get("jurisdiction", "unknown")
            row = out.setdefault((j, name), {"facts_extracted": 0, "unsupported": 0, "corrected": 0, "rejected": 0})
            row["facts_extracted"] += 1
            t = texts.get(f.get("doc_id"), "")
            ok = bool(t) and B.norm(f.get("passage") or "") in t and (f.get("amount") is None or amount_in(f["amount"], f.get("passage") or ""))
            if not ok and f.get("status") != "rejected":
                row["unsupported"] += 1
            if name == "checked":
                if f.get("status") == "rejected":
                    row["rejected"] += 1
                elif f.get("verdict") and not str(f["verdict"]).lower().startswith("supported"):
                    row["corrected"] += 1
    return out


def save(path, batch, rows):
    """Write this batch's rows, in place of any it already has, so scoring twice does not count it twice."""
    with open(path, newline="") as f:
        kept = [r for r in csv.DictReader(f) if r["batch"] != batch]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(kept + rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    run = os.path.abspath(a.run)
    batch = os.path.basename(run.rstrip("/"))
    meta = json.load(open(os.path.join(run, "meta.json"))) if os.path.exists(os.path.join(run, "meta.json")) else {}
    g = lambda k, key, d="": meta.get(k, {}).get(key, d)
    rows = []
    for slug in sorted(d for d in os.listdir(run) if os.path.isdir(os.path.join(run, d)) and os.path.exists(os.path.join(run, d, "searches.jsonl"))):
        r = {"date": meta.get("date", ""), "batch": batch, "jurisdiction": g("names", slug, slug), "role": "discovery",
             "model": g("models", "discovery"), "prompt_version": g("prompt_versions", "discovery"),
             "tokens": g("tokens", slug), "minutes": g("minutes", slug), "new_purchases": g("new_purchases", g("names", slug, slug)),
             "notes": g("notes", slug)}
        r.update(discovery_row(run, slug))
        rows.append(r)
    for (j, name), v in sorted(fact_rows(run).items()):
        role = "baseline" if name == "extracted" else "check"
        r = {"date": meta.get("date", ""), "batch": batch, "jurisdiction": j, "role": role, "model": g("models", role),
             "prompt_version": g("prompt_versions", role), "tokens": "", "minutes": "",
             "facts_loaded": g("loaded", j) if role == "check" else "", "notes": ""}
        r.update(v)
        if role == "baseline":
            r["corrected"] = r["rejected"] = ""
        rows.append(r)
    for role in ("baseline", "check"):
        if g("tokens", role):
            rows.append({"date": meta.get("date", ""), "batch": batch, "jurisdiction": "all (batch total)", "role": role,
                         "model": g("models", role), "prompt_version": g("prompt_versions", role),
                         "tokens": g("tokens", role), "minutes": g("minutes", role), "notes": "tokens and time for the whole batch"})
    w = csv.DictWriter(sys.stdout, COLS)
    w.writeheader()
    w.writerows(rows)
    if not a.dry_run:
        save(os.path.join(ROOT, "eval", "scorecard.csv"), batch, rows)


if __name__ == "__main__":
    main()
