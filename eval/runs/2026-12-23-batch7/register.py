"""Register batch 7 sources: a row in registry/sources.csv and an excerpt in data/text/ for each. Run once from the repo root."""
import csv, html, json, os, re, sys
sys.path.insert(0, "tools")
import excerpt
B = "eval/runs/2026-12-23-batch7"
NY, NJ, VT = "ny", "nj", "vt"
S = [  # id, jurisdiction, publisher, type, title, run folder, file, extra terms, state
 ("S-LEW-001","Lewis County","Lewis County","minutes","Legislature minutes, March 7, 2023 (Resolution 46)","lewis","fc67279f078bb78e.pdf","RESOLUTION NO. 46",NY),
 ("S-LEW-002","Lewis County","Lewis County","capital_plan","Adopted Capital Improvement Plan 2023-2028","lewis","45e0fba0ba46f096.pdf","Aerial Imag",NY),
 ("S-LEW-003","Lewis County","Lewis County","capital_plan","Adopted Capital Improvement Plan 2025-2030","lewis","f1ad810aeec4df11.pdf","Aerial Imag",NY),
 ("S-LEW-004","Lewis County","Lewis County","budget","2027 adopted county budget","lewis","be7a97eadaf23f21.pdf","Change Finder;Adopted on November",NY),
 ("S-TIO-001","Tioga County","Tioga County","minutes","2021 journal of the Legislature (Resolutions 293-21 and 302-21)","tioga","be11cc531940ffa5.pdf","Pictometry;Twelfth Regular Meeting",NY),
 ("S-TIO-002","Tioga County","Tioga County","minutes","2025 journal of the Legislature (Resolution 273-25)","tioga","8b24f7526a9752bf.pdf","26,928;Eighth Regular Meeting",NY),
 ("S-TIO-003","Tioga County","Tioga County","minutes","Legislature minutes, January 13, 2026 (Resolution 23-26)","tioga","bb54df1cda27a13e.pdf","Pictometry;First Regular Meeting",NY),
 ("S-TIO-004","Tioga County","Tioga County","report","Information technology department annual report, 2021","tioga","e632c92b38607d97.pdf","Imagery",NY),
 ("S-CPM-001","Cape May County, New Jersey","Cape May County","agenda","Commissioners' final agenda and papers, December 15, 2026 (Resolution 713-26)","cape-may","aad57f710a45ed92.pdf","Pictometry;C6-156;694-26 through;144,203",NJ),
 ("S-CPM-002","Cape May County, New Jersey","Cape May County Board of Taxation","minutes","Board of Taxation minutes, May 5, 2026","cape-may","3c1c848dc20013ed.pdf","Pictometry",NJ),
 ("S-NJS-007","State of New Jersey","New Jersey Office of GIS","web_page","Description of the 2020 statewide photo service","hunterdon","ef311edd2a1dde24.html","2020 statewide orthophotography",NJ),
 ("S-VTS-001","State of Vermont","State of Vermont (data.vermont.gov)","payment_ledger","Vermont vendor payments: rows for the imagery companies since 2016","vt-ledger","25b5c51598d242cf.json",None,VT),
 ("S-VTS-002","State of Vermont","State of Vermont (data.vermont.gov)","contract_list","Executed contracts for service: Sanborn","vt-ledger","4c9faef50aa61948.json","rows",VT),
 ("S-VTS-003","State of Vermont","State of Vermont (data.vermont.gov)","purchase_order","Purchase orders: Sanborn","vt-ledger","dc90197df04529d7.json","rows",VT),
 ("S-VTS-004","State of Vermont","Vermont Center for Geographic Information","testimony","Orthophotography testimony to House Corrections and Institutions, February 2, 2017","vt-state","3be3ca3f8c69dd7c.pdf","ACQUISITION PLAN;FEBRUARY 2",VT),
 ("S-VTS-005","State of Vermont","Vermont Center for Geographic Information","testimony","Capital bill memo to Senate Institutions, March 27, 2018","vt-state","cdcd6eff87715dcc.pdf","125k",VT),
 ("S-VTS-006","State of Vermont","Agency of Digital Services","testimony","Capital request for fiscal 2020 and 2021","vt-state","c0c2e3e3feea1da6.pdf","250,000",VT),
 ("S-VTS-007","State of Vermont","Vermont Center for Geographic Information","testimony","Orthophotography testimony to House Corrections and Institutions, February 4, 2021","vt-state","96e378685adf426e.pdf",[(1, 60)],VT),
 ("S-VTS-008","State of Vermont","Vermont Legislature","budget","Capital bill spreadsheet, Act 50 of 2021","vt-state","2a970841fe1234a4.pdf","Digital Orthophotography",VT),
 ("S-VTS-009","State of Vermont","Vermont Joint Fiscal Office","grant","Grant request JFO 3241, statewide lidar","vt-state","c0139773e9ae9a94.pdf",[(21, 24), (26, 27), (42, 52), (109, 136), (160, 206), (1591, 1592), (1865, 1880)],VT),
 ("S-VTS-010","State of Vermont","Vermont Center for Geographic Information","testimony","Lidar testimony to Senate Appropriations, January 17, 2023","vt-state","5772806549ac5311.pdf","1,734,000",VT),
]
OCR_TEXT = {"S-CPM-001": f"{B}/cape-may/raw/cape-may-packet-all.txt"}


with open("registry/sources.csv", newline="") as f:
    rows = list(csv.DictReader(f)); f.seek(0); cols = next(csv.reader(f))
have = {r["source_id"] for r in rows}
for sid, jur, pub, typ, title, folder, name, terms, st in S:
    path = f"{B}/{folder}/raw/{name}"
    fetched = [e for e in map(json.loads, open(f"{B}/{folder}/searches.jsonl")) if e.get("saved") == path]
    e = fetched[0]
    if name.endswith(".json"):
        rs = [r for r in json.load(open(path)) if "sanborn map" in str(r).lower()]
        text = "\n".join(" | ".join(f"{k}: {v}" for k, v in r.items()) for r in rs)
    elif name.endswith(".html"):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", open(path, errors="ignore").read()))))
        i = [m.start() for m in re.finditer(re.escape(terms), t)]
        text = t[max(0, i[0] - 400): i[-1] + 1400]
    else:
        full = open(OCR_TEXT.get(sid) or next(p for p in (path + ".txt", path[:-4] + ".txt") if os.path.exists(p)), errors="ignore").read()
        if isinstance(terms, list):  # line ranges, used where a wider cut would carry contact details
            text = "\n".join(f"----- [lines {a} to {b}] -----\n" + "\n".join(full.splitlines()[a - 1:b]) for a, b in terms)
        else:
            text = excerpt.excerpt(full, terms.split(";"), 12)[0]
    if terms:  # the payment ledger's rows are in data/snapshots/vt-payments-*.json
        with open(f"data/text/{sid}.txt", "w") as f:
            f.write(f"# {sid}: {title}, {path}\n{text.rstrip()}\n")
    if sid not in have:
        rows.append(dict(zip(cols, [sid, jur, pub, typ, title, e["url"], e["at"][:10], "tools/fetch.py (batch 7)", "allows (checked by tools/fetch.py)",
                                    name.rsplit(".", 1)[1], e["sha256_16"], f"Excerpt in data/text/{sid}.txt; full file in {B}, not committed" if terms else "Ledger rows saved in data/snapshots/vt-payments-*.json", st])))
with open("registry/sources.csv", "w", newline="") as f:
    w = csv.DictWriter(f, cols, lineterminator="\r\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "sources")
