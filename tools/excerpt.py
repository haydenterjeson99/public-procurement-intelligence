"""Cut a long document's text down to the passages extraction needs to read.

Year-long minutes and budget books run to hundreds of pages. This keeps a window of lines
around every imagery term (docs/pilot.md vocabulary) and around any extra terms given for the
document (an Open Book contract number, an amount, a budget account code). The text inside each
window is copied unchanged, so a quote taken from an excerpt is still found in the full text,
which is what the build and tools/score_batch.py check against.

Usage:
  .venv/bin/python tools/excerpt.py <text file> [--terms "X000737;33,790.25"] [--window 25] > excerpt.txt
  .venv/bin/python tools/excerpt.py --batch eval/runs/<batch>   (reads docs.csv, writes excerpts/<doc_id>.txt)
"""
import argparse, csv, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOCAB = r"ortho|imagery|aerial|pictometry|eagle ?view|oblique|planimetric|change detection|lidar|photogramm|geospatial|GIS Program Office|Information Technology Services"
CASED = r"\bITS\b|\bNYSOITS?\b"  # the state IT office's abbreviation; case-sensitive so "its" does not match
# Meeting headers: minutes print the meeting date once, often pages above the resolution. The nearest
# header above each excerpt is kept so extraction can date the resolution (batch 1 lost 5 dates).
MONTH = r"(january|february|march|april|may|june|july|august|september|october|november|december)"
HEADER = re.compile(r"called to order"
                    r"|^\s*(the\s+)?" + MONTH + r"\s+\d{1,2},?\s+\d{4},?\s+(regular|special|organizational|annual|adjourned|reconvened)"
                    r"|\b(monday|tuesday|wednesday|thursday|friday|saturday|sunday),?\s+" + MONTH + r"\s+\d{1,2},?\s+\d{4}", re.I)
NOT_HEADER = re.compile(r"minutes of|approv", re.I)  # lines that cite an earlier meeting
DATE_IN = re.compile(MONTH + r"\s+\d{1,2},?\s+\d{4}", re.I)


def excerpt(text, terms=(), window=25):
    lines = text.splitlines()
    pats = [re.compile(VOCAB, re.I), re.compile(CASED)] + [re.compile(re.escape(t), re.I) for t in terms if t.strip()]
    keep = set()
    for i, line in enumerate(lines):
        if any(p.search(line) for p in pats):
            keep.update(range(max(0, i - window), min(len(lines), i + window + 1)))
    headers = [i for i, line in enumerate(lines) if HEADER.search(line) and DATE_IN.search(line)
               and not NOT_HEADER.search(line) and not (i and NOT_HEADER.search(lines[i - 1]))]
    out, last = [], -2
    for i in sorted(keep):
        if i != last + 1:
            above = [h for h in headers if h < i]
            if above and above[-1] not in keep:
                h = above[-1]
                out.append(f"\n----- [nearest meeting header above, line {h + 1}] -----")
                out.append(lines[h])
            out.append(f"\n----- [excerpt from line {i + 1}] -----")
        out.append(lines[i])
        last = i
    return "\n".join(out).strip() + "\n", len(keep), len(lines)


def text_of(path):
    full = os.path.join(ROOT, path)
    if os.path.exists(full + ".txt"):
        full += ".txt"
    with open(full, encoding="utf-8", errors="ignore") as f:
        return f.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?")
    ap.add_argument("--terms", default="")
    ap.add_argument("--window", type=int, default=25)
    ap.add_argument("--batch")
    a = ap.parse_args()
    if a.batch:
        out_dir = os.path.join(a.batch, "excerpts")
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(a.batch, "docs.csv"), newline="") as f:
            for r in csv.DictReader(f):
                text, kept, total = excerpt(text_of(r["path"]), (r.get("extra_terms") or "").split(";"), a.window)
                with open(os.path.join(out_dir, r["doc_id"] + ".txt"), "w") as g:
                    g.write(f"# {r['doc_id']}: {r['jurisdiction']}, {r['path']}\n# {kept} of {total} lines kept\n{text}")
                print(f"{r['doc_id']}: kept {kept} of {total} lines")
    else:
        with open(a.file, encoding="utf-8", errors="ignore") as f:
            text, kept, total = excerpt(f.read(), a.terms.split(";"), a.window)
        sys.stdout.write(text)
        print(f"kept {kept} of {total} lines", file=sys.stderr)


if __name__ == "__main__":
    main()
