"""Score a run's facts against the reference key and against the source documents.

Usage: .venv/bin/python eval/score.py <run.json> [<run2.json> ...] [--json out.json]

Two kinds of checks:
- Against the source documents (no key needed): is each passage really in its document,
  and is the amount really in the passage? These count unsupported claims.
- Against eval/reference/key.json (model-made, see its "made_by"): which reference amounts
  were found, which extra facts were added, and whether stage, amount type, buyer and
  grouping match.
"""
import itertools, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import build as B  # noqa: E402

ALIASES = {
    "nys its": ["information technology", "nysoit", "its", "nys its", "office of information technology"],
    "nys dhses": ["homeland security", "dhses"],
}


def doc_texts():
    man = {r["doc_id"]: r["file"] for r in B.read_csv(os.path.join(ROOT, "eval", "manifest.csv"))}
    return {d: B.extract_text(os.path.join(ROOT, "eval", "sources", f)) for d, f in man.items()}


def amount_forms(a):
    a = float(a)
    forms = {f"{a:,.2f}", f"{a:.2f}", f"{a:.1f}", f"{a:,.0f}", f"{a:.0f}"} if a == int(a) else {f"{a:,.2f}", f"{a:.2f}", str(a)}
    return forms


def amount_in(text, a):
    t = text.replace(" ", "")
    return any(f in t for f in amount_forms(a)) or words_amount_in(text, a)


def words_amount_in(text, a):
    # Warren resolutions write amounts in words with the figure in parentheses; the figure check covers them.
    return False


def same_party(key_val, pred_val):
    if not key_val:
        return None
    if not pred_val:
        return False
    k, p = key_val.lower(), str(pred_val).lower()
    if k in p or p in k:
        return True
    return any(any(x in p for x in v) for kk, v in ALIASES.items() if kk == k)


def score(run_path, key, texts):
    preds = json.load(open(run_path))
    if isinstance(preds, dict):
        preds = preds.get("facts", [])
    preds = [p for p in preds if p.get("status") != "rejected"]
    for i, p in enumerate(preds):
        p["_i"] = i

    # document checks
    unsupported, passage_missing, amount_missing, unchecked = [], 0, 0, 0
    for p in preds:
        t = texts.get(p.get("doc_id"), "")
        if not t.strip():
            unchecked += 1
            continue
        ok_passage = bool(p.get("passage")) and B.norm(p["passage"]) in B.norm(t)
        ok_amount = p.get("amount") is not None and ok_passage and amount_in(p["passage"], p["amount"])
        if not ok_passage:
            passage_missing += 1
        elif not ok_amount:
            amount_missing += 1
        if not (ok_passage and ok_amount):
            unsupported.append(p)

    # key matching, per document, by amount (prefer an accepted amount type)
    matched, used = [], set()
    facts = sorted(key["facts"], key=lambda f: f.get("optional", False))
    missed = []
    for f in facts:
        cands = [p for p in preds if p["_i"] not in used and p.get("doc_id") == f["doc_id"]
                 and p.get("amount") is not None and abs(float(p["amount"]) - f["amount"]) < 0.01]
        ok_types = {f["amount_type"], *f.get("alt_amount_type", [])}
        cands.sort(key=lambda p: p.get("amount_type") not in ok_types)
        if cands:
            used.add(cands[0]["_i"])
            matched.append((f, cands[0]))
        elif not f.get("optional"):
            missed.append(f)
    # Since 2026-12-07 a repeat is listed in `also_in` instead of being its own fact. A missed key fact
    # counts as listed when a fact with the same amount names that document and the words it cites are there.
    def listed(f):
        for q in preds:
            if q.get("amount") is None or abs(float(q["amount"]) - f["amount"]) >= 0.01:
                continue
            for a in q.get("also_in") or []:
                start, t = B.norm(a.get("passage_start") or ""), B.norm(texts.get(f["doc_id"], ""))
                if a.get("doc_id") == f["doc_id"] and start and start in t and amount_in(t, f["amount"]):
                    return True
        return False

    as_repeat = [f for f in missed if listed(f)]
    missed = [f for f in missed if not listed(f)]
    extras = [p for p in preds if p["_i"] not in used]
    required = [f for f in key["facts"] if not f.get("optional")]
    matched_required = [m for m in matched if not m[0].get("optional")]
    no_fact_hits = [p for p in preds if p.get("doc_id") in key.get("no_fact_docs", [])]

    def acc(pairs, test):
        vals = [test(f, p) for f, p in pairs]
        vals = [v for v in vals if v is not None]
        return (sum(vals), len(vals))

    stage = acc(matched, lambda f, p: p.get("stage") in {f["stage"], *f.get("alt_stage", [])})
    atype = acc(matched, lambda f, p: p.get("amount_type") in {f["amount_type"], *f.get("alt_amount_type", [])})
    buyer = acc(matched, lambda f, p: same_party(f.get("buyer"), p.get("buyer")))
    paid = sum(1 for p in preds if p.get("stage") == "paid" or p.get("amount_type") == "payment")

    # grouping: pairwise agreement among matched facts that carry a group
    grouped = [(f, p) for f, p in matched if p.get("group")]
    tp = fp = fn = 0
    for (f1, p1), (f2, p2) in itertools.combinations(grouped, 2):
        same_key, same_pred = f1["project"] == f2["project"], p1["group"] == p2["group"]
        tp += same_key and same_pred
        fp += (not same_key) and same_pred
        fn += same_key and (not same_pred)
    group_f1 = (2 * tp / (2 * tp + fp + fn)) if grouped and (2 * tp + fp + fn) else None

    return {
        "run": os.path.relpath(run_path, ROOT),
        "facts_output": len(preds),
        "reference_found": f"{len(matched_required)}/{len(required)}",
        "listed_as_repeat": len(as_repeat),
        "found_or_listed": f"{len(matched_required) + len(as_repeat)}/{len(required)}",
        "recall": round(len(matched_required) / len(required), 3),
        "extras": len(extras),
        "unsupported": len(unsupported),
        "unsupported_detail": {"passage_not_in_document": passage_missing, "amount_not_in_passage": amount_missing,
                               "scans_not_text_checked": unchecked},
        "facts_from_no_fact_doc_D14": len(no_fact_hits),
        "paid_facts": paid,
        "stage_correct": f"{stage[0]}/{stage[1]}",
        "amount_type_correct": f"{atype[0]}/{atype[1]}",
        "buyer_correct": f"{buyer[0]}/{buyer[1]}",
        "grouping_pairwise_f1": None if group_f1 is None else round(group_f1, 3),
        "missed": [f"{f['doc_id']} {f['amount']} {f['amount_type']}" for f in missed],
        "extra_list": [f"{p.get('doc_id')} {p.get('amount')} {p.get('amount_type')} | {str(p.get('passage'))[:70]}" for p in extras],
        "unsupported_list": [f"{p.get('doc_id')} {p.get('amount')} | {str(p.get('passage'))[:70]}" for p in unsupported],
    }


if __name__ == "__main__":
    args = sys.argv[1:]
    out = None
    if "--json" in args:
        out = args[args.index("--json") + 1]
        args = [a for a in args if a not in ("--json", out)]
    key = json.load(open(os.path.join(ROOT, "eval", "reference", "key.json")))
    texts = doc_texts()
    results = [score(a, key, texts) for a in args]
    for r in results:
        print(f"\n== {r['run']}")
        for k, v in r.items():
            if k in ("run", "missed", "extra_list", "unsupported_list"):
                continue
            print(f"  {k:28s} {v}")
        for k in ("missed", "extra_list", "unsupported_list"):
            if r[k]:
                print(f"  {k}:")
                for x in r[k]:
                    print("    -", x)
    if out:
        json.dump(results, open(out, "w"), indent=1)
