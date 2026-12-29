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
import argparse, datetime as dt, email, hashlib, io, json, os, re, subprocess, sys, tempfile, time
import urllib.error, urllib.parse, urllib.request, urllib.response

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


class Rules:
    """robots.txt read by RFC 9309: the longest matching rule wins, an equal Allow beats a Disallow, and * and $ work.

    Python's own robotparser takes the first match and ignores wildcards, so until 2026-12-23 this tool
    could refuse a page the site allows ("Allow: /*.pdf") or fetch one it refuses ("Disallow: /*?print=")."""

    def __init__(self, text):
        self.groups, agents, open_group = [], [], False
        for line in text.lstrip("\ufeff").splitlines():
            key, sep, value = line.split("#", 1)[0].partition(":")
            key, value = key.strip().lower(), value.strip()
            if not sep:
                continue
            if key == "user-agent":
                if not open_group:
                    agents, open_group = [], True
                    self.groups.append((agents, [], []))
                agents.append(value.lower())
            elif key in ("allow", "disallow", "crawl-delay") and self.groups:
                open_group = False
                if key == "crawl-delay":
                    try:
                        self.groups[-1][2].append(float(value))
                    except ValueError:
                        pass
                elif value:
                    self.groups[-1][1].append((key == "allow", value))

    def _mine(self, agent):
        name = agent.split("/")[0].lower()
        named = [g for g in self.groups if any(a != "*" and a and a.split("/")[0] in name for a in g[0])]
        return named or [g for g in self.groups if "*" in g[0]]

    @staticmethod
    def _norm(s):
        return urllib.parse.quote(urllib.parse.unquote(s), safe="/*$?=&%:;,+@!'()~")

    def can_fetch(self, agent, url):
        u = urllib.parse.urlsplit(url)
        target = self._norm((u.path or "/") + ("?" + u.query if u.query else ""))
        best = (-1, True)
        for _, rules, _ in self._mine(agent):
            for allow, rule in rules:
                rule = self._norm(rule)
                body = rule[:-1] if rule.endswith("$") else rule
                pattern = ".*".join(re.escape(part) for part in body.split("*")) + ("$" if rule.endswith("$") else "")
                if re.match(pattern, target, re.S):
                    best = max(best, (len(rule), allow))
        return best[1]

    def crawl_delay(self, agent):
        return max((d for g in self._mine(agent) for d in g[2]), default=None)


def curl_response(req, timeout):
    """One request through the system's curl, for sites that need TLS 1.3, which this Python lacks.

    Same User-Agent, certificates checked, redirects not followed: urllib handles them, so each one is still
    checked against robots.txt."""
    with tempfile.TemporaryDirectory() as d:
        head, body = os.path.join(d, "head"), os.path.join(d, "body")
        r = subprocess.run(["curl", "-sS", "--proto", "=https", "--compressed", "-m", str(int(timeout or 60)), "-A", UA,
                            "-D", head, "-o", body, "--", req.full_url], capture_output=True, text=True)
        if r.returncode:
            raise urllib.error.URLError(r.stderr.strip() or f"curl exit {r.returncode}")
        block = open(head, encoding="latin-1").read().replace("\r\n", "\n").strip().split("\n\n")[-1]
        first, _, rest = block.partition("\n")
        data = open(body, "rb").read() if os.path.exists(body) else b""
    resp = urllib.response.addinfourl(io.BytesIO(data), email.message_from_string(rest), req.full_url, int(first.split()[1]))
    resp.msg = "OK"
    return resp


class NewerTLS(urllib.request.HTTPSHandler):
    """Python's own connection first; curl only when the site says the TLS version is too old."""

    def https_open(self, req):
        try:
            return super().https_open(req)
        except urllib.error.URLError as e:
            if "ALERT_PROTOCOL_VERSION" not in str(e):
                raise
            return curl_response(req, req.timeout)


def robots(url, run):
    """Return (allowed, reason, crawl_delay) for this URL under the project's rules."""
    parts = urllib.parse.urlsplit(url)
    origin = f"{parts.scheme}://{parts.netloc}"
    path, cache = _cache(run)
    if origin not in cache:
        rurl = origin + "/robots.txt"
        try:
            req = urllib.request.Request(rurl, headers={"User-Agent": UA})
            with urllib.request.build_opener(NewerTLS()).open(req, timeout=30) as r:
                text = r.read().decode("utf-8", errors="ignore")
                status = r.status
        except urllib.error.HTTPError as e:
            text, status = "", e.code
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            text, status = None, str(e)
        if text and re.match(r"\s*<(!doctype|html)", text, re.I):  # the site answers with a web page: no rules to read
            text, status = "", f"{status}, but the answer is a web page"
        cache[origin] = {"status": status, "text": text, "read": dt.date.today().isoformat()}
        json.dump(cache, open(path, "w"), indent=1)
        log(run, {"tool": "robots.txt", "url": rurl, "status": status})
    c = cache[origin]
    if c["text"] is None:
        return False, f"robots.txt could not be read ({c['status']}); not fetching", 0
    if c["status"] in (401, 403):
        return False, f"robots.txt returned {c['status']}; treated as a refusal", 0
    if str(c["status"])[:1] == "5" or c["status"] == 429:  # RFC 9309: a server error means the rules are unknown, so stay out
        cache.pop(origin)  # ask again next time instead of remembering a passing error
        json.dump(cache, open(path, "w"), indent=1)
        return False, f"robots.txt could not be read (server error {c['status']}); not fetching, try again later", 0
    if not c["text"].strip():
        return True, f"no robots.txt ({c['status']})", 0
    rp = Rules(c["text"])
    blocked = [a for a in AI_AGENTS if not rp.can_fetch(a, url)]
    if blocked:
        return False, f"robots.txt disallows {', '.join(blocked)} for this path", 0
    if not rp.can_fetch(UA, url):
        return False, "robots.txt disallows this path for all agents", 0
    other = [a for a in OTHER_AI if not rp.can_fetch(a, url)]
    delay = rp.crawl_delay(UA) or rp.crawl_delay("ClaudeBot") or 0
    note = "allowed" + (f" (blocks {', '.join(other)} but not Claude agents)" if other else "")
    return True, note, float(delay)


def pdf_note(url, run):
    """For a refused page, say whether the same site allows PDF files. File hosts often refuse everything else."""
    parts = urllib.parse.urlsplit(url)
    if parts.path.lower().endswith(".pdf"):
        return ""
    ok, _, _ = robots(f"{parts.scheme}://{parts.netloc}/files/minutes.pdf", run)
    return " PDF files on this site are ALLOWED, so do not mark the place blocked: read its PDFs." if ok else ""


def true_ext(ext, body):
    """The file type its first bytes show, where a site's address or label says otherwise."""
    if body[:5] == b"%PDF-":
        return ".pdf"
    if body[:4] in (b"II*\0", b"MM\0*"):
        return ".tif"
    if body[:4] == b"PK\x03\x04" and ext in (".html", ".pdf"):
        return ".docx" if b"word/" in body else ".xlsx" if b"xl/" in body else ".zip"
    if ext == ".pdf" and b"%PDF-" not in body[:1024]:
        return ".html"
    return ext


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
        # Python 3.9 does not know 308 (permanent redirect); it works like 307 for a GET.
        return super().redirect_request(req, fp, 307 if code == 308 else code, msg, headers, newurl)

    http_error_308 = urllib.request.HTTPRedirectHandler.http_error_302


def open_checked(url, run, timeout=90):
    """Open a URL whose robots.txt was already checked, checking every redirect on the way."""
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    return urllib.request.build_opener(NewerTLS(), CheckedRedirect(run)).open(req, timeout=timeout)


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
    ext = true_ext(ext, body)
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
        print(("ALLOWED" if ok else "BLOCKED") + f": {reason}" + (f" (crawl delay {delay:g} s)" if delay else "") + ("" if ok else "." + pdf_note(a.url, a.run)))
    else:
        log(a.run, {"tool": a.tool, "query": a.query, "results": a.results, "useful": a.useful, "note": a.note})
        print("logged")
