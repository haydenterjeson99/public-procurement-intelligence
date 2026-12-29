"""Register batch 10 sources: a row in registry/sources.csv and an excerpt in data/text/ for each. Run from the repo root."""
import csv, glob, html, json, re
B = "eval/runs/2026-12-29-batch10"
PE, DE, HU = "Perry County, Pennsylvania", "Delaware County, Pennsylvania", "Hudson County, New Jersey"
PH = "Philadelphia, Pennsylvania"
S = [  # id, jurisdiction, publisher, type, title, folder, file, terms, characters kept before and after, state
 ("S-PRY-001", PE, "Perry County", "solicitation", "Aerial photography request for proposals, October 14, 2024", "perry", "f6242973063b7321.pdf", "REQUEST FOR PROPOSAL", 5, 1840, "pa"),
 ("S-PRY-002", PE, "Perry County", "minutes", "Commissioners' minutes, November 18, 2024", "perry", "cbaab1d0159574d2.pdf", "Solicitor Bunt opened the one proposal", 1100, 400, "pa"),
 ("S-PRY-003", PE, "Perry County", "minutes", "Commissioners' minutes, January 6, 2025", "perry", "7cd2dfdcc02dce07.pdf", "approve the agreement with Pictometry", 100, 1100, "pa"),
 ("S-PRY-004", PE, "Perry County", "budget", "2027 approved budget (2025 spending)", "perry", "f2aeff3ea3d26096.pdf", "SERV:CONTRACT/FLIGHT", 60, 160, "pa"),
 ("S-PRY-005", PE, "Perry County", "budget", "2026 final budget (2023 spending)", "perry", "c7f5657d0ca0b03d.pdf", "SERV:CONTRACT/PICTOMETRY", 60, 160, "pa"),
 ("S-DEL-001", DE, "Delaware County", "minutes", "County Council minutes, November 29, 2017", "delaware-pa", "983afe018289a01a.pdf", "approving Agenda Item 17", 50, 450, "pa"),
 ("S-PHL-001", PH, "City of Philadelphia", "contract_register", "Professional services contracts, fiscal 2016, fourth quarter", "philadelphia", "aef26e4c6f5537da.csv", "1220457,122045704", 0, 420, "pa"),
 ("S-PHL-002", PH, "City of Philadelphia", "contract_register", "Professional services contracts, fiscal 2017, fourth quarter", "philadelphia", "a31d98e255825248.csv", "1620423,162042301", 0, 230, "pa"),
 ("S-PHL-003", PH, "City of Philadelphia", "contract_register", "Professional services contracts, fiscal 2018, second quarter", "philadelphia", "298a4026dbced0cb.csv", "1620423,162042301", 0, 230, "pa"),
 ("S-PHL-004", PH, "City of Philadelphia", "contract_register", "Professional services contracts, fiscal 2018, fourth quarter", "philadelphia", "31ac31c1cfbbab05.csv", "1620423,162042302", 0, 230, "pa"),
 ("S-PHL-005", PH, "City of Philadelphia", "contract_register", "Professional services contracts, fiscal 2020, third quarter", "philadelphia", "ed8bc9e9e529e1b0.csv", "1620423,162042303", 0, 480, "pa"),
 ("S-PHL-006", PH, "City of Philadelphia", "contract_register", "eContract Philly Renewal Certification List", "philadelphia", "39c5b3e7e8a2e0bd.aspx", "Pictometry", 0, 0, "pa"),
 ("S-PHL-007", PH, "City of Philadelphia", "contract_register", "eContract Philly Notice of Intent to Contract List", "philadelphia", "0e3e368de04ce1b6.aspx", "21230804131123", 0, 0, "pa"),
 ("S-PHL-008", PH, "City of Philadelphia", "contract_register", "eContract Philly executed contracts list", "philadelphia", "161cf5314bb8d42c.aspx", "21230804131123", 0, 0, "pa"),
 ("S-PHL-009", PH, "City of Philadelphia", "report", "Planimetric data request: questions and answers, September 2023", "philadelphia", "4f648463d02ef6e7.pdf", "Who is the imagery provider", 10, 700, "pa"),
 ("S-PHL-010", PH, "Philadelphia City Council", "budget", "Office of Innovation and Technology budget detail, fiscal 2026", "philadelphia", "c69f77f9ed1cee1e.pdf", "Pictometry", 0, 100, "pa"),
 ("S-PHL-011", PH, "Philadelphia City Council", "budget", "Office of Innovation and Technology budget detail, fiscal 2027", "philadelphia", "df27e074c4c87b46.pdf", "PGW in exchange for the license", 0, 300, "pa"),
 ("S-HUD-001", HU, "Hudson County", "agenda", "Commissioners' agenda, March 25, 2021", "hudson", "cdd916d000dda55f.pdf", "SHI International", 60, 420, "nj"),
 ("S-HUD-002", HU, "Hudson County", "agenda", "Commissioners' agenda, April 13, 2022", "hudson", "04fa17a2843981ba.pdf", "Dell Marketing", 200, 260, "nj"),
 ("S-HUD-003", HU, "Hudson County", "agenda", "Commissioners' agenda, April 13, 2023", "hudson", "7b4894b883e11475.pdf", "Dell Marketing Linux", 300, 420, "nj"),
 ("S-HUD-004", HU, "Hudson County", "agenda", "Commissioners' agenda, April 11, 2024", "hudson", "6487240710d62115.pdf", "Dell Marketing (20)", 200, 420, "nj"),
 ("S-HUD-005", HU, "Hudson County", "agenda", "Commissioners' agenda, April 9, 2026", "hudson", "feac0bace4fdf0f4.pdf", "DELL Marketing", 350, 300, "nj"),
 ("S-HUD-006", HU, "Hudson County", "minutes", "Transcript of the commissioners' meeting, April 9, 2026", "hudson", "1015ccb7c3243662.pdf", "Resolution 20 has been", 20, 1700, "nj"),
]
# Budget pages: the headings and the line as printed, read from the page image, because the text copy splits the columns.
P26 = "Name of Contractor or Provider | Fiscal 2024 Actual Obligations | Fiscal 2025 Original Appropriation | Fiscal 2025 Estimated Obligations | Fiscal 2026 Proposed Budget | purpose\n"
P27 = "Name of Contractor or Provider | Fiscal 2025 Actual Obligations | Fiscal 2026 Original Appropriation | Fiscal 2026 Estimated Obligations | Fiscal 2027 Proposed Budget | purpose\n"
IMAGE = {
 "S-PRY-004": "[PDF page 53, General Fund, Tax Assessment, read from the page image]\n2024 Budget | 2024 Actual | 2025 Budget | 2025 Actual | 2026 Budget | 2027 Budget\n01.4106.377.04.00.413600 SERV:CONTRACT/FLIGHT - | - | 53,300 | 52,446 | 52,446 | 52,446",
 "S-PRY-005": "[PDF page 53, General Fund, Tax Assessment, read from the page image]\n2023 Budget | 2023 Actual | 2024 Budget | 2024 Actual | 2025 Budget | 2026 Budget\n01.4106.377.02.00.413600 SERV:CONTRACT/PICTOMETRY 75,404 | 1,100 | 1,100 | - | 11,700 | 1,100",
 "S-PHL-006": "[heading of the list]\nRenewal Certification List. The inclusion of each contract or lease on the renewal list below indicates that its renewal or extension has been certified by the department commissioner or agency head as being \"in the best interest of the City.\"",
 "S-PHL-007": "[heading of the list]\nNotice of Intent to Contract List",
 "S-PHL-010": "[PDF page 19, General Fund, read from the page]\n" + P26 + "251 Pictometry International Corp. 37,290 | 25,000 | 25,000 | 25,000 | GIS Software Development\n[PDF page 87, Water Fund]\n251 Pictometry 64,000 | 136,000 | 136,000 | 436,000 | Digital Aerial Imagery\n[PDF page 98, Aviation Fund]\n251 Pictometry 30,000 | 30,000 | 30,000 | 30,000 | Digital Aerial Imagery",
 "S-PHL-011": "[PDF page 19, General Fund, read from the page]\n" + P27 + "251 Pictometry International Corp. 25,000 | 25,000 | 25,000 | 25,000 | GIS Software Development\n[PDF page 87, Water Fund]\n251 Pictometry 300,000 | 436,000 | 436,000 | 136,000 | Digital Aerial Imagery\n[PDF page 99, Aviation Fund]\n251 Pictometry 30,000 | 30,000 | 30,000 | 30,000 | Digital Aerial Imagery\n[PDF page 25, Digital Orthographic Aerial Imagery - PGW, award period 7/1/19 - 7/1/27]\nFiscal 2025 Actual Obligations | Fiscal 2026 Original Appropriations | Fiscal 2026 Estimated Obligations | Fiscal 2027 Proposed Budget | Increase\n200 Purchase of Services (blank) | 123,368 | 123,368 | 183,368 | 60,000\n[same page, Summary by Funding Source]\nFiscal 2025 Actual Revenues | Fiscal 2026 Original Budget | Fiscal 2026 Estimated Revenues | Fiscal 2027 Proposed Budget | Increase\n300 Other Governments (blank) | 123,368 | 123,368 | 183,368 | 60,000",
}


def text_of(path):
    if path.endswith(".html"):
        b = open(path, "rb").read()
        t = b.decode("utf-16") if b[:2] in (b"\xff\xfe", b"\xfe\xff") else b.decode("utf-16-le", "ignore") if b[1:2] == b"\0" else b.decode("utf8", "ignore")
        return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", " ", t))))
    if path.endswith(".aspx"):  # lists: keep the rows for this company or this request only
        keep = [r for r in open(path + ".txt", errors="ignore") if re.search("Pictometry|21230804131123", r)]
        return "".join(keep)
    if path.endswith(".csv"):
        rows = list(open(path, encoding="utf-8-sig", errors="ignore"))
        return "".join([rows[0]] + [r for r in rows if "Pictometry" in r])
    if path.endswith(".json"):
        return open(path).read()
    return open(path + ".txt", errors="ignore").read()


rows = list(csv.DictReader(open("registry/sources.csv", newline="")))
cols = list(rows[0])
have = {r["source_id"] for r in rows}
for sid, jur, pub, typ, title, folder, name, term, before, after, st in S:
    path = f"{B}/{folder}/raw/{name}"
    e = next(e for e in map(json.loads, open(f"{B}/{folder}/searches.jsonl")) if e.get("saved") == path)
    t = re.sub(r"(?<!\d)\(?\d{3}\)?[ -]\d{3}-\d{4}(?!\d)", "[phone removed]", text_of(path))
    m = [x.start() for x in re.finditer(re.escape(term).replace(r"\ ", r"\s+"), t)]
    if not m:
        raise SystemExit(f"{sid}: '{term}' not found")
    i = next((x for x in m if re.search(r"(?i)pictometry|aerial phot", t[x:x + after])), m[0])
    if name.endswith((".aspx", ".csv")):
        i, before, after = 0, 0, len(t)
    head = t[:350].strip() + "\n[...]\n" if typ in ("minutes", "agenda", "report", "budget") else ""
    open(f"data/text/{sid}.txt", "w").write(f"# {sid}: {title}, {path}\n{head}{t[max(0, i - before): i + after].rstrip()}\n" + (f"[...]\n{IMAGE[sid]}\n" if sid in IMAGE else ""))
    if sid not in have:
        rows.append(dict(zip(cols, [sid, jur, pub, typ, title, e["url"], e["at"][:10], "tools/fetch.py (batch 10)", "allows (checked by tools/fetch.py)",
                                    name.rsplit(".", 1)[1], e["sha256_16"], f"Excerpt in data/text/{sid}.txt; full file in {B}, not committed", st])))
with open("registry/sources.csv", "w", newline="") as f:
    w = csv.DictWriter(f, cols, lineterminator="\r\n"); w.writeheader(); w.writerows(rows)
print(len(rows), "sources")
