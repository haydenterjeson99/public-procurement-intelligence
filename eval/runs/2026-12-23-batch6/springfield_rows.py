"""Print the rows of Springfield's Open Checkbook files that name an imagery company. Run from the repo root."""
import glob, html, json, re, zipfile
WHO = re.compile(r"nearmap|pictometry|eagle ?view|sanborn|nv5|quantum spatial|vexcel|kucera|aerial|col-east|bluesky|geospatial", re.I)
urls = {}
for d in ("springfield", "springfield-pay"):
    for line in open(f"eval/runs/2026-12-23-batch6/{d}/searches.jsonl"):
        e = json.loads(line)
        if (e.get("saved") or "").endswith(".xlsx"):
            urls[e["saved"]] = e["url"].split("/")[-1]
for path, name in sorted(urls.items(), key=lambda x: x[1]):
    z = zipfile.ZipFile(path)
    shared = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", x))) for x in re.findall(r"(?s)<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode())]
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    print("==", name, path[-21:])
    for m in re.finditer(r'(?s)<row r="(\d+)".*?</row>', sheet):
        cells = [shared[int(v)] if 't="s"' in a else v for a, v in re.findall(r"(?s)<c ([^>]*)>.*?<v>([^<]*)</v>", m.group(0))]
        if m.group(1) in "12" or WHO.search(" ".join(cells)):
            print("  ", m.group(1), cells if m.group(1) != "2" or "ENDOR" in str(cells).upper() else "")
