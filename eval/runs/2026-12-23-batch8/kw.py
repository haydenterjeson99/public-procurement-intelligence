"""Fetch pages through tools/fetch.py and print only the lines that mention imagery. Usage: kw.py <slug> <url>..."""
import html, re, subprocess, sys
B = "eval/runs/2026-12-23-batch8/"
KW = re.compile(r"(?i)eagle ?view|pictomet|nearmap|vexcel|sanborn|quantum spatial|nv5|ortho-?(photo|imag)|aerial (phot|imag|survey|flight)|oblique|lidar|planimetric|aerial|imagery|digital imag|changefind|dewberry|kucera|keystone aerial|axis geo|woolpert")
slug = sys.argv[1]
for u in sys.argv[2:]:
    out = subprocess.run([".venv/bin/python", "tools/fetch.py", "get", u, "--run", B + slug, "--note", "batch 8 discovery"], capture_output=True, text=True)
    first = (out.stdout.strip().splitlines() or ["?"])
    m = re.search(r"saved (\S+)", out.stdout)
    print("##", u, "|", first[0][:110], "|", m.group(1).split("/")[-1] if m else "|".join(first[1:3])[:150])
    if not m: continue
    p = m.group(1)
    raw = open(p, "rb").read()
    if raw[:4] == b"%PDF":
        t = subprocess.run(["pdftotext", "-layout", p, "-"], capture_output=True, text=True).stdout
        import os
        if len(t.strip()) < 200 and os.path.exists(p + ".txt"): t = open(p + ".txt", errors="ignore").read()
        pages = t.split("\f")
        print("   pages", len(pages) - 1, "chars", len(t))
        n = 0
        for i, pg in enumerate(pages, 1):
            last = -500
            for k in KW.finditer(pg):
                if k.start() - last < 350 or n > 9: continue
                last = k.start(); n += 1
                print(f"   p{i}:", re.sub(r"\s+", " ", pg[max(0, k.start() - 200):k.start() + 350]))
    else:
        t = raw.decode("utf8", "ignore")
        links = {(h, re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", a)).strip()[:80]) for h, a in re.findall(r'(?s)<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', t)}
        lk = [l for l in links if re.search(r"(?i)minut|agenda|budget|resolution|board|legisl|commission|freeholder|council|imagery|meeting", l[0] + l[1])]
        tx = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", t))))
        for k in list(KW.finditer(tx))[:4]: print("   hit:", tx[max(0, k.start() - 150):k.start() + 250])
        for l in sorted(lk)[:45]: print("   link:", l[1], "->", l[0][:160])
