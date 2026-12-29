"""Print where the research stands: saved work, the last batch and its missing steps, totals, bids, leads and the queue.

Read-only, apart from a `git fetch`. The keep-searching skill (.claude/skills/keep-searching/SKILL.md) runs it first.
Usage: .venv/bin/python tools/where_we_are.py [--offline]
"""
import collections, csv, glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def sh(*cmd):
    try:
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return r.stdout.rstrip() if r.returncode == 0 else None


def rows(path):
    with open(os.path.join(ROOT, path), newline="") as f:
        return list(csv.DictReader(f))


def batch_number(name):
    m = re.search(r"-batch(\d+)$", name)
    return int(m.group(1)) if m else None


def missing_steps(root, name):
    """The steps of docs/research-loop.md that left no file for this batch, in order."""
    run, out = os.path.join(root, "eval", "runs", name), []

    def has(*parts):
        return os.path.exists(os.path.join(root, *parts))

    if not glob.glob(os.path.join(run, "*", "sources.jsonl")):
        out.append("discovery (no sources.jsonl)")
    if not has("eval", "runs", name, "docs.csv"):
        out.append("list of documents (docs.csv)")
    if not (has("eval", "runs", name, "extracted.json") or has("eval", "runs", name, "checked.json")):
        out.append("extraction (extracted.json)")
    if not has("eval", "runs", name, "checked.json"):
        out.append("check by a second reader (checked.json)")
    else:
        with open(os.path.join(run, "checked.json")) as f:
            if any("no second reader" in (x.get("verdict") or "") for x in json.load(f)):
                out.append("check by a second reader (checked.json says there was none)")
    with open(os.path.join(root, "eval", "scorecard.csv"), newline="") as f:
        if name not in {r["batch"] for r in csv.DictReader(f)}:
            out.append("score (eval/scorecard.csv)")
    if not has("eval", "results", name + ".md"):
        out.append(f"review (eval/results/{name}.md)")
    with open(os.path.join(root, "docs", "run-log.md")) as f:
        if not re.search(rf"batch {batch_number(name)}\b", f.read()):
            out.append("run log entry (docs/run-log.md)")
    return out


def main():
    offline = "--offline" in sys.argv
    print("SAVED WORK")
    if not offline and sh("git", "fetch", "origin") is None:
        print("  could not reach GitHub; the numbers below may be old")
    changed = (sh("git", "status", "--porcelain") or "").splitlines()
    ahead = sh("git", "rev-list", "--count", "origin/main..HEAD")
    behind = sh("git", "rev-list", "--count", "HEAD..origin/main")
    print(f"  branch {sh('git', 'branch', '--show-current')}: {len(changed)} uncommitted paths, "
          f"{ahead} commits not pushed, {behind} commits to pull")
    for line in changed[:15]:
        print("   ", line)

    for b in (sh("git", "branch", "-a", "--no-merged", "HEAD", "--format=%(refname:short)") or "").splitlines():
        print(f"  UNFINISHED work on branch {b}: {sh('git', 'log', '-1', '--format=%ad %s', '--date=short', b)}")

    print("\nBATCHES")
    names = sorted((os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "eval", "runs", "*")) if batch_number(os.path.basename(p))),
                   key=batch_number)
    for name in names[-3:]:
        miss = missing_steps(ROOT, name)
        print(f"  {name}: " + ("finished" if not miss else "UNFINISHED, missing " + "; ".join(miss)))
    if names:
        print(f"  the next batch is number {batch_number(names[-1]) + 1}")

    print("\nIN THE DATABASE (last build)")
    with open(os.path.join(ROOT, "site", "data", "records.json")) as f:
        states = json.load(f)["meta"]["states"]
    for st, s in states.items():
        c = s.get("counts")
        print(f"  {st}: " + (f"{c['projects']} purchases, {c['verified_events']} steps, {c['sources']} sources" if s["live"] else "not started"))

    print("\nWEEKLY BID CHECK")
    for board in ("nyscr", "ctsource", "commbuys", "njstart"):
        snaps = sorted(glob.glob(os.path.join(ROOT, "data", "snapshots", f"{board}-20*.json")))
        print(f"  {board}: last saved {snaps[-1][-15:-5] if snaps else 'never'}")
    if not offline:
        issues = sh("gh", "issue", "list", "--state", "open", "--limit", "20")
        print("  open issues: " + ("could not be read" if issues is None else issues or "none"))

    print("\nOPEN LEADS")
    leads = [r for r in rows("registry/leads.csv") if r["status"] == "open"]
    count = collections.Counter(r["state"] for r in leads)
    print(f"  {len(leads)} open: " + ", ".join(f"{k} {v}" for k, v in count.most_common()))

    print("\nQUEUE (registry/queue.csv, lowest number first)")
    queue = [r for r in rows("registry/queue.csv") if r["status"] == "queued"]
    for r in sorted(queue, key=lambda r: int(r["priority"])):
        print(f"  {r['priority']} {r['state']} {r['jurisdiction']}: {r['reason']}")

    print("\nNEXT (docs/next.md)")
    path = os.path.join(ROOT, "docs", "next.md")
    print(open(path).read() if os.path.exists(path) else "  missing")


if __name__ == "__main__":
    main()
