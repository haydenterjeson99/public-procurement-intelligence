"""Register batch 6 sources: a row in registry/sources.csv and an excerpt in data/text/ for each. Run once from the repo root."""
import csv, glob, html, json, os, re, sys
sys.path.insert(0, "tools")
import excerpt
B = "eval/runs/2026-12-23-batch6"
NJ, MA, NY = "nj", "ma", "ny"
S = [  # id, jurisdiction, publisher, type, title, run folder, file, extra terms, state
 ("S-BRG-001","Bergen County, New Jersey","Bergen County","resolution","Resolution 692-20, October 7, 2020","bergen","b983fb75ab1927a7.json","NearMap",NJ),
 ("S-BRG-002","Bergen County, New Jersey","Bergen County","resolution","Resolution 904-22, October 6, 2022","bergen","07200820b0623303.json","NearMap",NJ),
 ("S-BRG-003","Bergen County, New Jersey","Bergen County","resolution","Resolution 1399-23, November 29, 2023","bergen","e6ed365813d76ecb.json","Nearmap",NJ),
 ("S-BRG-004","Bergen County, New Jersey","Bergen County","resolution","Resolution 1439-24, December 4, 2024","bergen","a023c7e310444641.json","Nearmap",NJ),
 ("S-BRG-005","Bergen County, New Jersey","Bergen County","resolution","Resolution 1527-25, November 12, 2025","bergen","9189a9d43f6e5364.json","Nearmap",NJ),
 ("S-MNM-001","Monmouth County, New Jersey","Township of Aberdeen","resolution","Township of Aberdeen Resolution 2021-110, August 19, 2021","monmouth","e7b52a50ca2e331d.pdf","Nearmap;LEAP;August 19",NJ),
 ("S-OCN-001","Ocean County, New Jersey","Ocean County","agenda","Board agenda, March 2, 2016","ocean","78fb9f55b6f20b47.pdf","March 2, 2016",NJ),
 ("S-NJS-001","State of New Jersey","New Jersey Geospatial Forum","minutes","Geospatial Forum minutes, October 2, 2019","nj-state","cec2fefb113147e2.pdf","October 2, 2019",NJ),
 ("S-NJS-002","State of New Jersey","New Jersey Geospatial Forum","minutes","Geospatial Forum minutes, December 4, 2019","nj-state","7dd7ab98aefebe9e.pdf","December 4",NJ),
 ("S-NJS-003","State of New Jersey","New Jersey Geospatial Forum","minutes","Geospatial Forum minutes, June 5, 2019","nj-state","b032cb11087af7ee.pdf","June 5",NJ),
 ("S-NJS-004","State of New Jersey","New Jersey Office of GIS","web_page","NJGIN news archive","nj-state","c67528179a88c305.html","Quantum Spatial",NJ),
 ("S-NJS-005","State of New Jersey","New Jersey Office of GIS","web_page","NJGIN imagery news, November and December 2026","nj-state","5c5c9d61f9ebef48.html","2025 aerial",NJ),
 ("S-NJS-006","State of New Jersey","New Jersey Geospatial Forum","agenda","Geospatial Forum agenda, March 5, 2026","nj-state","e29d2b69ad9346bb.pdf","NV5;March 5",NJ),
 ("S-ORL-001","Orleans County","Orleans County","minutes","Legislature minutes, January 27, 2026 (Resolution 71-126)","orleans","2f713517475d64cb.pdf","Pictometry;January 27, 2026",NY),
 ("S-ORL-002","Orleans County","Orleans County","budget","2021 adopted county budget","orleans","9d88fcde1701af1c.pdf","PICTOMETRY",NY),
 ("S-SPR-001","City of Springfield, Massachusetts","City of Springfield","payment_ledger","Open Checkbook, non-payroll payments, fiscal 2024","springfield-pay","03fc734a93b9fcfa.xlsx",(1,2,470),MA),
 ("S-SPR-002","City of Springfield, Massachusetts","City of Springfield","payment_ledger","Open Checkbook, non-payroll payments, fiscal 2025","springfield","a9142a04a9435231.xlsx",(1,2,371),MA),
 ("S-SPR-003","City of Springfield, Massachusetts","City of Springfield","payment_ledger","Open Checkbook, non-payroll payments, fiscal 2026 (June 26, 2026 file)","springfield","f5984e819a4724d7.xlsx",(1,348),MA),
] + json.load(open(B + "/more_sources.json"))


def xlsx_rows(path, rows):
    import datetime as dt, zipfile
    z = zipfile.ZipFile(path)
    shared = [html.unescape("".join(re.findall(r"<t[^>]*>([^<]*)</t>", x))) for x in re.findall(r"(?s)<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode())]
    sheet, out = z.read("xl/worksheets/sheet1.xml").decode(), []
    for r in rows:
        m = re.search(rf'(?s)<row r="{r}"[ >].*?</row>', sheet).group(0)
        c = [shared[int(v)] if 't="s"' in a else v for a, v in re.findall(r"(?s)<c ([^>]*)>.*?<v>([^<]*)</v>", m)]
        if re.fullmatch(r"\d+\.\d{3,}", c[-1]) or (len(c) == 6 and r > 2):  # last cell is an Excel date, amount before it
            c[4] = f"{float(c[4]):.2f}"
            c[5] = "invoice date " + (dt.date(1899, 12, 30) + dt.timedelta(days=int(c[5]))).isoformat()
        out.append(f"[Excel row {r}] " + " | ".join(c))
    return "\n".join(out)


with open("registry/sources.csv", newline="") as f:
    rows = list(csv.DictReader(f)); f.seek(0); cols = next(csv.reader(f))
have = {r["source_id"] for r in rows}
for sid, jur, pub, typ, title, folder, name, terms, st in S:
    path = f"{B}/{folder}/raw/{name}"
    fetched = [e for e in map(json.loads, open(f"{B}/{folder}/searches.jsonl")) if e.get("saved") == path]
    e = fetched[0]
    if name.endswith(".xlsx"):
        text = xlsx_rows(path, terms)
    elif name.endswith(".html"):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", open(path, errors="ignore").read()))))
        i = [m.start() for m in re.finditer(re.escape(terms), t)]
        text = t[max(0, i[0] - 400): i[-1] + 500]
    else:
        full = open(next(p for p in (path + ".txt", path[:-4] + ".txt") if os.path.exists(p)), errors="ignore").read()
        text = excerpt.excerpt(full, terms.split(";"), 12)[0]
    with open(f"data/text/{sid}.txt", "w") as f:
        f.write(f"# {sid}: {title}, {path}\n{text.rstrip()}\n")
    if sid not in have:
        rows.append(dict(zip(cols, [sid, jur, pub, typ, title, e["url"], e["at"][:10], "tools/fetch.py (batch 6)", "allows (checked by tools/fetch.py)",
                                    name.rsplit(".", 1)[1], e["sha256_16"], f"Excerpt in data/text/{sid}.txt; full file in {B}, not committed", st])))
with open("registry/sources.csv", "w", newline="") as f:
    w = csv.DictWriter(f, cols, lineterminator="\r\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "sources")
