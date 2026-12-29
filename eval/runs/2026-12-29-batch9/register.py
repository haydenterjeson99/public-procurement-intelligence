"""Register batch 9 sources: a row in registry/sources.csv and an excerpt in data/text/ for each. Run from the repo root."""
import csv, glob, html, json, re
B = "eval/runs/2026-12-29-batch9"
AD, GR, CA, BL, EL = [f"{x} County, Pennsylvania" for x in ("Adams", "Greene", "Carbon", "Blair", "Elk")]
S = [  # id, jurisdiction, publisher, type, title, folder, file, terms, characters kept before and after, state
 ("S-ADA-001", AD, "Adams County", "minutes", "Commissioners' minutes, January 23, 2019", "adams", "767b14392211a76a.pdf", "Eagleview Pictometry", 300, 500, "pa"),
 ("S-ADA-002", AD, "Adams County", "minutes", "Commissioners' minutes, June 26, 2019", "adams", "6cac3355e80a2a00.pdf", "with Pictometry International", 300, 600, "pa"),
 ("S-ADA-003", AD, "Adams County", "agenda", "Commissioners' agenda, September 22, 2021", "adams", "dd25a908d45ed4d6.pdf", "Phiel to sign the Notice to Proceed", 250, 950, "pa"),
 ("S-ADA-004", AD, "Adams County", "minutes", "Commissioners' minutes, December 10, 2025", "adams", "05bb6c2e02529a89.pdf", "Pictometry International", 300, 750, "pa"),
 ("S-GPA-001", GR, "Greene County", "minutes", "Commissioners' minutes, September 3, 2020", "greene-pa", "ffa8a7883f1046b4.pdf", "PICTOMETRY", 250, 400, "pa"),
 ("S-GPA-002", GR, "Greene County", "minutes", "Commissioners' minutes, October 8, 2020", "greene-pa", "63d24ac637d502c7.pdf", "Amendment request from Pictometry", 250, 450, "pa"),
 ("S-GPA-003", GR, "Greene County", "web_page", "County news: aerial photos to be updated, October 19, 2020", "greene-pa", "826b4701fe02b563.html", "The County of Greene has contracted", 0, 2700, "pa"),
 ("S-GPA-004", GR, "Greene County", "web_page", "County news: new aerial photos in use, February 9, 2021", "greene-pa", "5b62dea47b65abfa.html", "9 February 2021", 0, 1300, "pa"),
 ("S-GPA-005", GR, "Greene County", "web_page", "County mapping page: Pictometry since 2006", "greene-pa", "488e99f03723ae80.html", "Eagleview/Pictometry Online", 0, 800, "pa"),
 ("S-CRB-007", CA, "Carbon County", "web_page", "County map service: 2021 aerial photos", "carbon", "d10ba503f9dee9b1.json", "2021 Carbon County Aerial Imagery", 30, 350, "pa"),
 ("S-CRB-001", CA, "Carbon County", "minutes", "Commissioners' minutes, November 30, 2017 (item 17-493)", "carbon", "c3669c43da9d4b34.pdf", "#17-493", 0, 1000, "pa"),
 ("S-CRB-002", CA, "Carbon County", "minutes", "Commissioners' minutes, September 14, 2023 (item 23-449)", "carbon", "1f1ab2e3298a5cf6.pdf", "#23-449", 50, 1100, "pa"),
 ("S-CRB-003", CA, "Carbon County", "budget", "2022 final budget (2021 spending)", "carbon", "a45efe06594006a4.pdf", "Aerial Photography", 60, 160, "pa"),
 ("S-CRB-004", CA, "Carbon County", "budget", "2024 reopened budget (2023 spending)", "carbon", "74633f1d159a72bb.pdf", "Aerial Photography", 60, 160, "pa"),
 ("S-CRB-005", CA, "Carbon County", "budget", "2026 budget (2024 and 2025 spending)", "carbon", "92737b1651baef10.pdf", "Aerial Photography", 60, 160, "pa"),
 ("S-CRB-006", CA, "Carbon County", "budget", "2027 budget (2026 spending)", "carbon", "a5344fda5bc2f9fd.pdf", "Aerial Photography", 60, 160, "pa"),
 ("S-BLA-001", BL, "Blair County", "minutes", "Commissioners' work session, July 24, 2018 (Resolution 272-2018)", "blair", "1753686fff3ee4f9.pdf", "Resolution 272-2018", 1700, 1500, "pa"),
 ("S-BLA-002", BL, "Blair County", "minutes", "Commissioners' work session, September 11, 2018 (Resolution 331-2018)", "blair", "62c2281af64ea1e0.pdf", "Grant Wills requested approval to amend", 50, 1500, "pa"),
 ("S-BLA-003", BL, "Blair County", "minutes", "Commissioners' work session, August 11, 2020 (Resolution 324-2020)", "blair", "9b6e2ec726c52a5d.pdf", "324-2020", 300, 1000, "pa"),
 ("S-BLA-004", BL, "Blair County", "agenda", "Commissioners' agenda, September 9, 2021 (Resolution 375-2021)", "blair", "8242a5a631505bd7.pdf", "375-2021", 100, 1100, "pa"),
 ("S-BLA-005", BL, "Blair County", "minutes", "Commissioners' work session, October 17, 2023 (2024 flight)", "blair", "a91735b1ae4db72f.pdf", "Lift Letter", 500, 900, "pa"),
 ("S-BLA-006", BL, "Blair County", "minutes", "Commissioners' minutes, October 19, 2023 (Resolution 499-2023)", "blair", "b9b3691759af8791.pdf", "499-2023", 100, 1000, "pa"),
 ("S-ELK-001", EL, "Elk County", "minutes", "Commissioners' minutes, June 18, 2026", "elk", "ed8ea4f16566d2c4.pdf", "Request by Assessment, one year", 0, 600, "pa"),
]
# Budget pages: the headings and the line as printed, read from the page image, because the text copy puts each figure on its own line.
H = "Department 4170 - Geographic Info Systems, read from the page image]\n"
IMAGE = {
 "S-GPA-003": "[date printed at the top of the same page]\n19 October 2020",
 "S-BLA-003": "[later heading in the same file, above Resolution 324-2020]\nMEETING RECONVENED: FRIDAY, AUGUST 14, 2020, 12 NOON",
 "S-CRB-003": "[PDF page 23, " + H + "2021 Adopted Budget | 2021 Amended Budget | 2021 Actual Amount | 2022 Dept Head Requested | 2022 County Admin | 2022 Proposed Final\n6000.6731 Aerial Photography 12,129.00 | 12,134.00 | 12,129.84 | 26,130.00 | 14,134.00 | 14,134.00",
 "S-CRB-004": "[PDF page 22, " + H + "2023 Actual Amount | 2023 Adopted Budget | 2023 Amended Budget | 2023 Dept Head Projected | 2024 Dept Head Requested | 2024 Proposed Final | 2024 Final Adoption\n6000.6731 Aerial Photography 12,129.83 | 14,134.00 | 12,606.00 | 12,129.00 | 22,395.00 | 22,395.00 | 22,395.00\nRun by the county on 02/15/2024",
 "S-CRB-005": "[PDF page 23, " + H + "2024 Actual Amount | 2025 Adopted Budget | 2025 Amended Budget | 2025 Actual Amount | 2026 Dept Head Requested | 2026 Proposed Final\n6000.6731 Aerial Photography 21,420.00 | 22,395.00 | 22,130.00 | 21,420.00 | 22,395.00 | 22,395.00\nRun by the county on 12/16/2025",
 "S-CRB-006": "[PDF page 23, " + H + "2026 Adopted Budget | 2026 Amended Budget | 2026 Actual Amount | 2026 Dept Head Projected | 2027 Dept Head Requested | 2027 Proposed Final\n6000.6731 Aerial Photography 22,395.00 | 21,445.00 | 21,420.00 | 21,420.00 | 22,395.00 | 22,395.00\nRun by the county on 12/17/2026",
}


def text_of(path):
    if path.endswith(".html"):
        b = open(path, "rb").read()
        t = b.decode("utf-16") if b[:2] in (b"\xff\xfe", b"\xfe\xff") else b.decode("utf-16-le", "ignore") if b[1:2] == b"\0" else b.decode("utf8", "ignore")
        return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", t))))
    if path.endswith(".json"):
        return open(path).read()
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
    i = next((x for x in m if re.search(r"(?i)pictometry|aerial phot", t[x:x + after])), m[0])
    head = t[:350].strip() + "\n[...]\n" if typ in ("minutes", "agenda", "report", "budget") else ""
    open(f"data/text/{sid}.txt", "w").write(f"# {sid}: {title}, {path}\n{head}{t[max(0, i - before): i + after].rstrip()}\n" + (f"[...]\n{IMAGE[sid]}\n" if sid in IMAGE else ""))
    if sid not in have:
        rows.append(dict(zip(cols, [sid, jur, pub, typ, title, e["url"], e["at"][:10], "tools/fetch.py (batch 9)", "allows (checked by tools/fetch.py)",
                                    name.rsplit(".", 1)[1], e["sha256_16"], f"Excerpt in data/text/{sid}.txt; full file in {B}, not committed", st])))
with open("registry/sources.csv", "w", newline="") as f:
    w = csv.DictWriter(f, cols, lineterminator="\r\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "sources")
