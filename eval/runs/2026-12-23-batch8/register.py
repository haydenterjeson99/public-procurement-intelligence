"""Register batch 8 sources: a row in registry/sources.csv and an excerpt in data/text/ for each. Run from the repo root."""
import csv, glob, html, json, re
B = "eval/runs/2026-12-23-batch8"
DV, GL, BU, PA = "Delaware Valley Regional Planning Commission", "Gloucester County, New Jersey", "Bucks County, Pennsylvania", "Commonwealth of Pennsylvania"
S = [  # id, jurisdiction, publisher, type, title, folder, file, terms, characters kept before and after, state
 ("S-MET-008", "Greater Bridgeport Planning Region", "MetroCOG", "resolution", "Resolution package, December 22, 2026", "metrocog", "24bf11bcde0b3b0e.pdf", "AERIAL PICTOMETRY UPDATE", 100, 1900, "ct"),
 ("S-MET-009", "Greater Bridgeport Planning Region", "MetroCOG", "minutes", "Draft council minutes, December 22, 2026", "metrocog", "cdc341241e9b7900.pdf", "b. Regional Pictometry Flight", 0, 800, "ct"),
 ("S-GLO-001", GL, "Gloucester County", "agenda", "Freeholders' agenda, March 28, 2018 (item A-9)", "gloucester", "4f8242eb8f71ed64.pdf", "A-9 ", 0, 800, "nj"),
 ("S-GLO-002", GL, "Gloucester County", "minutes", "Freeholders' minutes, March 28, 2018 (Resolution 51069)", "gloucester", "defc1d4fc7c54a9b.pdf", "51069 RESOLUTION", 150, 700, "nj"),
 ("S-GLO-003", GL, "Gloucester County", "agenda", "Freeholders' agenda, March 6, 2019 (item A-2)", "gloucester", "818b3fbc6b430ccd.pdf", "A-2 ", 0, 800, "nj"),
 ("S-GLO-004", GL, "Gloucester County", "minutes", "Freeholders' minutes, March 6, 2019 (Resolution 51737)", "gloucester", "a03b0310b5ebd5df.pdf", "51737 RESOLUTION", 150, 800, "nj"),
 ("S-BUC-001", BU, "Bucks County Planning Commission", "report", "Board packet, January 4, 2017", "bucks", "48b50b400e532801.pdf", "Southeastern Pennsylvania Shared", 50, 1000, "pa"),
 ("S-BUC-002", BU, "Bucks County Planning Commission", "report", "Board packet, March 1, 2017", "bucks", "dc2e3d0d0c96a9ec.pdf", "Southeastern Pennsylvania Shared", 50, 1700, "pa"),
 ("S-BUC-003", BU, "Bucks County Planning Commission", "report", "Board packet, June 7, 2017", "bucks", "73cb005b8c2d8e89.pdf", "Southeastern Pennsylvania Shared", 50, 1000, "pa"),
 ("S-DVR-001", DV, "Delaware Valley Regional Planning Commission", "budget", "Aerial imagery project 48203, fiscal 2025 transportation program", "dvrpc", "484c267a44d00244.html", "48203 |", 0, 2300, "pa"),
 ("S-DVR-002", DV, "Pennsylvania Spatial Data Access (Penn State)", "web_page", "Description of the commission's 2025 county photos", "pasda", "fd4d4ea2dfb627d7.html", "This orthoimagery consists", 300, 500, "pa"),
 ("S-DVR-003", DV, "Delaware Valley Regional Planning Commission", "web_page", "About the commission: the counties it serves", "dvrpc", "721271d4556417e4.html", "We serve Bucks", 100, 300, "pa"),
 ("S-PAS-001", PA, "Pennsylvania Spatial Data Access (Penn State)", "report", "Annual report, July 2018 to June 2019", "pasda", "ff96335334464670.pdf", "PEMA Statewide Aerial Imagery Program", 100, 1900, "pa"),
 ("S-PAS-002", PA, "Pennsylvania Spatial Data Access (Penn State)", "report", "Annual report with 2021 and 2022 photo deliveries", "pasda", "a114f968165cdaaa.pdf", "The PEMA Statewide Aerial Imagery", 50, 1350, "pa"),
 ("S-PAS-003", PA, "Pennsylvania Spatial Data Access (Penn State)", "report", "Annual report, 2022-2023", "pasda", "f8b00667cddcf210.pdf", "The PEMA Statewide Aerial Imagery", 50, 1600, "pa"),
]
# Lines read from the page image of a scanned page, kept with the excerpt.
ORDER = "Product includes 9-inch GSD oblique frame images (4-way), 9-inch GSD orthogonal frame images"
IMAGE = {
 "S-GLO-001": f"[PDF page 125, order form, read from the page image]\nIMAGERY - COMMUNITY - 4-way (C5) (9in) - Per Sector\n{ORDER}\n$29,400.00\nTOTAL 36,190 (handwritten over the printed total)",
 "S-GLO-003": f"[PDF page 44, order form, read from the page image]\nIMAGERY - COMMUNITY - 4-way (C5) (9in) - Per Sector\n{ORDER}\n$29,400.00\n[PDF page 41, resolution, read from the page image]\nthe Treasurer has certified the availability of funds in the amount of $9,047.50 (the amount of the initial deposit pursuant to the contracts)",
 "S-PAS-002": "[PDF page 6, table heading, read from the page image]\nPEMA Cycle 1 Imagery (at project completion) - July 2021\nMosaics: 67 counties",
}


def text_of(path):
    if path.endswith(".html"):
        b = open(path, "rb").read()
        t = b.decode("utf-16") if b[:2] in (b"\xff\xfe", b"\xfe\xff") else b.decode("utf-16-le", "ignore") if b[1:2] == b"\0" else b.decode("utf8", "ignore")
        return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", t))))
    return open(path + ".txt", errors="ignore").read()


rows = list(csv.DictReader(open("registry/sources.csv", newline="")))
cols = list(rows[0])
have = {r["source_id"] for r in rows}
for sid, jur, pub, typ, title, folder, name, term, before, after, st in S:
    path = f"{B}/{folder}/raw/{name}"
    e = next(e for e in map(json.loads, open(f"{B}/{folder}/searches.jsonl")) if e.get("saved") == path)
    t = text_of(path)
    m = [x.start() for x in re.finditer(re.escape(term).replace(r"\ ", r"\s+"), t)]
    if not m:
        raise SystemExit(f"{sid}: '{term}' not found")
    i = next((x for x in m if re.search(r"(?i)pictometry", t[x:x + after])), m[0])
    head = t[:350].strip() + "\n[...]\n" if typ in ("minutes", "agenda", "report") else ""
    open(f"data/text/{sid}.txt", "w").write(f"# {sid}: {title}, {path}\n{head}{t[max(0, i - before): i + after].rstrip()}\n" + (f"[...]\n{IMAGE[sid]}\n" if sid in IMAGE else ""))
    if sid not in have:
        rows.append(dict(zip(cols, [sid, jur, pub, typ, title, e["url"], e["at"][:10], "tools/fetch.py (batch 8)", "allows (checked by tools/fetch.py)",
                                    name.rsplit(".", 1)[1], e["sha256_16"], f"Excerpt in data/text/{sid}.txt; full file in {B}, not committed", st])))
with open("registry/sources.csv", "w", newline="") as f:
    w = csv.DictWriter(f, cols, lineterminator="\r\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "sources")
