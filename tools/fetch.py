"""Fetch a public page or file for research, with the project's access rules built in.

Every research agent uses this instead of curl, so the rules are enforced by code, not by memory:
- robots.txt is read for every host (including api. and file subdomains) before the first request,
  and cached per run. If it disallows any Claude or Anthropic agent for that path, the fetch is
  refused and logged as blocked.
- A redirect to another address is checked the same way before it is followed (added 2026-12-21).
- Crawl-delay is honored per host.
- Every request, refused or not, is appended to <run>/searches.jsonl.
- The file is saved under <run>/raw/ with its SHA-256; PDFs and Word files get a text copy and a
  note when they are scans with no text layer.

Usage:
  .venv/bin/python tools/fetch.py get <url> --run <run_dir> [--note "why"]
  .venv/bin/python tools/fetch.py robots <url> --run <run_dir>
  .venv/bin/python tools/fetch.py log --run <run_dir> --tool "web search" --query "..." --results N --useful yes|no [--note "..."]
"""
import argparse, datetime as dt, hashlib, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from urllib import robotparser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = "ppi-research/0.1 (Claude Code)"
# Agent names whose exclusion the project treats as a refusal of AI research (CLAUDE.md, docs/pilot.md).
AI_AGENTS = ["ClaudeBot", "Claude-SearchBot", "Claude-User", "Claude-Web", "anthropic-ai"]
OTHER_AI = ["GPTBot", "ChatGPT-User"]


def log(run, entry):
    os.makedirs(run, exist_ok=True)
    entry = {"at": dt.datetime.now().isoformat(timespec="seconds"), **entry}
    with open(os.path.join(run, "searches.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")


def _cache(run):
    os.makedirs(run, exist_ok=True)
    path = os.path.join(run, "robots.json")
    return path, (json.load(open(path)) if os.path.exists(path) else {})


def robots(url, run):
    """Return (allowed, reason, crawl_delay) for this URL under the project's rules."""
    parts = urllib.parse.urlsplit(url)
    origin = f"{parts.scheme}://{parts.netloc}"
    path, cache = _cache(run)
    if origin not in cache:
        rurl = origin + "/robots.txt"
        try:
            req = urllib.request.Request(rurl, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=30) as r:
                text = r.read().decode("utf-8", errors="ignore")
                status = r.status
        except urllib.error.HTTPError as e:
            text, status = "", e.code
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            text, status = None, str(e)
        cache[origin] = {"status": status, "text": text, "read": dt.date.today().isoformat()}
        json.dump(cache, open(path, "w"), indent=1)
        log(run, {"tool": "robots.txt", "url": rurl, "status": status})
    c = cache[origin]
    if c["text"] is None:
        return False, f"robots.txt could not be read ({c['status']}); not fetching", 0
    if c["status"] in (401, 403):
        return False, f"robots.txt returned {c['status']}; treated as a refusal", 0
    if not c["text"].strip():
        return True, f"no robots.txt ({c['status']})", 0
    rp = robotparser.RobotFileParser()
    rp.parse(c["text"].splitlines())
    blocked = [a for a in AI_AGENTS if not rp.can_fetch(a, url)]
    if blocked:
        return False, f"robots.txt disallows {', '.join(blocked)} for this path", 0
    if not rp.can_fetch(UA, url):
        return False, "robots.txt disallows this path for all agents", 0
    other = [a for a in OTHER_AI if not rp.can_fetch(a, url)]
    delay = rp.crawl_delay(UA) or rp.crawl_delay("ClaudeBot") or 0
    note = "allowed" + (f" (blocks {', '.join(other)} but not Claude agents)" if other else "")
    return True, note, float(delay)


class RobotsRefused(Exception):
    pass


class CheckedRedirect(urllib.request.HTTPRedirectHandler):
    """Read the target's robots.txt before following a redirect; stop if it refuses."""

    def __init__(self, run):
        self.run = run

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        ok, reason, _ = robots(newurl, self.run)
        if not ok:
            raise RobotsRefused(f"redirects to {newurl}: {reason}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def open_checked(url, run, timeout=90):
    """Open a URL whose robots.txt was already checked, checking every redirect on the way."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.build_opener(CheckedRedirect(run)).open(req, timeout=timeout)


def get(url, run, note=None):
    ok, reason, delay = robots(url, run)
    if not ok:
        log(run, {"tool": "fetch", "url": url, "blocked": True, "reason": reason, "note": note})
        print(f"BLOCKED: {url}\n  {reason}")
        return None
    host = urllib.parse.urlsplit(url).netloc
    last_path = os.path.join(run, "last_request.json")
    last = json.load(open(last_path)) if os.path.exists(last_path) else {}
    wait = max(delay, 1.0) - (time.time() - last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    try:
        with open_checked(url, run) as r:
            body, status, ctype = r.read(), r.status, r.headers.get("Content-Type", "")
    except RobotsRefused as e:
        log(run, {"tool": "fetch", "url": url, "blocked": True, "reason": str(e), "note": note})
        print(f"BLOCKED: {url}\n  {e}")
        return None
    except urllib.error.HTTPError as e:
        body, status, ctype = b"", e.code, ""
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        body, status, ctype = b"", str(e), ""
    last[host] = time.time()
    json.dump(last, open(last_path, "w"))
    entry = {"tool": "fetch", "url": url, "status": status, "bytes": len(body), "robots": reason, "note": note}
    if not body:
        log(run, entry)
        print(f"FAILED ({status}): {url}")
        return None
    sha = hashlib.sha256(body).hexdigest()
    ext = os.path.splitext(urllib.parse.urlsplit(url).path)[1].lower()
    if not ext or len(ext) > 6:
        ext = ".pdf" if "pdf" in ctype else ".json" if "json" in ctype else ".html"
    raw = os.path.join(run, "raw")
    os.makedirs(raw, exist_ok=True)
    out = os.path.join(raw, sha[:16] + ext)
    with open(out, "wb") as f:
        f.write(body)
    entry.update({"saved": os.path.relpath(out, ROOT), "sha256_16": sha[:16]})
    text_note = ""
    if ext in (".pdf", ".doc", ".docx", ".xls", ".xlsx"):
        sys.path[:0] = [os.path.join(ROOT, "pipeline"), os.path.join(ROOT, "tools")]
        import build
        try:
            text = build.extract_text(out)
        except Exception as e:  # noqa: BLE001 - report and keep going
            text = ""
            text_note = f"text extraction failed: {e}"
        if text.strip():
            with open(out + ".txt", "w") as f:
                f.write(text)
            entry["text"] = os.path.relpath(out + ".txt", ROOT)
        else:
            entry["scan"] = True
            text_note = text_note or "no text layer (scan)"
            if ext == ".pdf":
                import ocr
                if ocr.available() and ocr.page_count(out) <= ocr.AUTO_PAGES:
                    ocr.run(out)
                    entry["text"], entry["ocr"] = os.path.relpath(out + ".txt", ROOT), True
                    text_note = "scan read by OCR: check any quote against the page image (tools/ocr.py <pdf> --image N)"
                else:
                    text_note += f"; {ocr.page_count(out)} pages: run tools/ocr.py on it (--pages to limit)"
    log(run, entry)
    print(f"OK {status}: {url}\n  saved {entry['saved']}" + (f"\n  text {entry['text']}" if "text" in entry else "")
          + (f"\n  NOTE {text_note}" if text_note else ""))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["get", "robots", "log"])
    ap.add_argument("url", nargs="?")
    ap.add_argument("--run", required=True)
    ap.add_argument("--note")
    ap.add_argument("--tool")
    ap.add_argument("--query")
    ap.add_argument("--results")
    ap.add_argument("--useful")
    a = ap.parse_args()
    if a.cmd == "get":
        sys.exit(0 if get(a.url, a.run, a.note) else 2)
    elif a.cmd == "robots":
        ok, reason, delay = robots(a.url, a.run)
        print(("ALLOWED" if ok else "BLOCKED") + f": {reason}" + (f" (crawl delay {delay:g} s)" if delay else ""))
    else:
        log(a.run, {"tool": a.tool, "query": a.query, "results": a.results, "useful": a.useful, "note": a.note})
        print("logged")
