"""Build the warehouse from committed inputs.

Inputs: schema/schema.sql, registry/*.csv, data/verified/*.yaml, data/snapshots/*.csv.
Output: build/warehouse.duckdb and build/export/*.parquet.

The database is rebuilt from scratch on every run, so running twice gives the same rows.
Run: .venv/bin/python pipeline/build.py [--db PATH] [--no-export]
"""
import argparse, csv, datetime as dt, glob, hashlib, json, os, re, sys

import duckdb, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_VERSION = 1


class BuildError(Exception):
    pass


def p(*parts):
    return os.path.join(ROOT, *parts)


def read_text(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def load_yaml(path):
    return yaml.safe_load(read_text(path))


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def read_openbook(path):
    # Open Book exports start with a one-line disclaimer before the header.
    with open(path, newline="", encoding="utf-8") as f:
        lines = f.read().splitlines()
    start = next(i for i, l in enumerate(lines) if l.startswith('"TRANSACTION TYPE"'))
    return list(csv.DictReader(lines[start:]))


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def parse_date(v):
    """Return (date, precision) from YYYY, YYYY-MM, YYYY-MM-DD, MM/DD/YYYY or a date object."""
    if v in (None, ""):
        return None, None
    if isinstance(v, dt.date):
        return v, "day"
    if isinstance(v, int):
        return dt.date(v, 1, 1), "year"
    s = str(v).strip()
    if re.fullmatch(r"\d{4}", s):
        return dt.date(int(s), 1, 1), "year"
    if re.fullmatch(r"\d{4}-\d{2}", s):
        y, m = s.split("-")
        return dt.date(int(y), int(m), 1), "month"
    if re.fullmatch(r"\d{2}/\d{2}/\d{4}", s):
        return dt.datetime.strptime(s, "%m/%d/%Y").date(), "day"
    return dt.date.fromisoformat(s), "day"


# ---------- text of local source copies, for passage checks ----------

def source_text_map():
    """source_id -> extracted text, for sources with a local copy in eval/sources."""
    out = {}
    man = p("eval", "manifest.csv")
    if not os.path.exists(man):
        return out
    for r in read_csv(man):
        path = p("eval", "sources", r["file"])
        if os.path.exists(path):
            text = extract_text(path)
            if text and text.strip():
                out.setdefault(r["source_id"], "")
                out[r["source_id"]] += "\n" + text
    return out


def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in (".txt", ".csv"):
            return read_text(path)
        if ext == ".pdf":
            import pypdf
            return "\n".join((pg.extract_text() or "") for pg in pypdf.PdfReader(path).pages)
        if ext == ".docx":
            import zipfile
            xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8", "ignore")
            xml = re.sub(r"</w:p>", "\n", xml)
            return re.sub(r"<[^>]+>", "", xml)
        if ext == ".doc":
            import subprocess
            r = subprocess.run(["textutil", "-convert", "txt", "-stdout", path], capture_output=True, text=True)
            return r.stdout
        if ext == ".xls":
            import xlrd
            book = xlrd.open_workbook(path)
            rows = []
            for sh in book.sheets():
                for i in range(sh.nrows):
                    cells = [str(c.value) for c in sh.row(i) if str(c.value).strip()]
                    if cells:
                        rows.append(" | ".join(cells))
            return "\n".join(rows)
    except Exception as e:  # a missing optional reader should not stop the build
        print(f"  warning: could not read {os.path.basename(path)}: {e}", file=sys.stderr)
    return ""


def norm(s):
    s = s.replace("’", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", s).strip().lower()


STRUCTURED_LOCATORS = ("histories", "Open Book", "worksheet")


# ---------- build ----------

def build(db_path, export=True, verbose=True, verified_dir=None):
    verified_dir = verified_dir or p("data", "verified")
    if os.path.exists(db_path):
        os.remove(db_path)
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    con = duckdb.connect(db_path)
    con.execute(read_text(p("schema", "schema.sql")))
    con.execute("INSERT INTO schema_version VALUES (?, ?, ?)",
                [SCHEMA_VERSION, dt.datetime.now(dt.timezone.utc).replace(tzinfo=None), "built by pipeline/build.py"])

    # registry
    sources = read_csv(p("registry", "sources.csv"))
    source_ids = set()
    for s in sources:
        if s["source_id"] in source_ids:
            raise BuildError(f"duplicate source_id {s['source_id']}")
        source_ids.add(s["source_id"])
        needs_ocr = "OCR" in (s["format"] or "")
        con.execute("INSERT INTO source_documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)", [
            s["source_id"], s["jurisdiction"], s["publisher"], s["source_type"], s["title"], s["url"],
            s["date_checked"] or None, s["access_method"], s["robots_txt"], s["format"], s["sha256_16"] or None,
            needs_ocr, s["notes"]])
        con.execute("INSERT INTO retrievals VALUES (?,?,?)", [s["source_id"], s["date_checked"] or None, s["sha256_16"] or None])
    for r in read_csv(p("registry", "searches.csv")):
        con.execute("INSERT INTO searches VALUES (?,?,?,?,?,?,?)", list(r.values()))
    for r in read_csv(p("registry", "leads.csv")):
        con.execute("INSERT INTO leads VALUES (?,?,?,?,?,?,?,?)", list(r.values()))

    # reference data
    ref = load_yaml(os.path.join(verified_dir, "reference.yaml"))
    jur_ids, org_ids = set(), set()
    for j in ref["jurisdictions"]:
        con.execute("INSERT INTO jurisdictions VALUES (?,?,?,?,?,?,?,?,?)", [
            j["id"], j["name"], j["kind"], j.get("county"), j.get("contained_in"), j.get("fips"), None, None, j.get("notes")])
        jur_ids.add(j["id"])
    for o in ref["organizations"]:
        con.execute("INSERT INTO organizations VALUES (?,?,?,?,?)", [o["id"], o["name"], o["kind"], o.get("jurisdiction"), o.get("notes")])
        org_ids.add(o["id"])
    aliases = dict(ref.get("aliases", {}))
    for c in ref.get("coverage", []):
        con.execute("INSERT INTO coverage VALUES (?,?,?,?,?,?,?)", [
            c["jurisdiction"], c["source_type"], c.get("date_from"), c.get("date_to"), c.get("last_success"), c["status"], c.get("gaps")])

    def ensure_org_from_name(name):
        """Map a source's name to an org, creating a county or city government if needed."""
        if name in aliases:
            return aliases[name]
        m = re.fullmatch(r"(.+) COUNTY OF", name)
        if m:
            cname = m.group(1).title().replace("St ", "St. ")
            jid, oid = f"ny-county-{slug(m.group(1))}", f"org-{slug(m.group(1))}-county"
            kind, jname = "county", f"{cname} County"
        elif name == "NEW YORK CITY OF":
            jid, oid, kind, jname = "ny-city-new-york", "org-new-york-city", "city", "New York City"
        else:
            oid = f"org-{slug(name)}"
            if oid not in org_ids:
                con.execute("INSERT INTO organizations VALUES (?,?,?,?,?)", [oid, name.title(), "other", None, "created by import"])
                org_ids.add(oid)
            aliases[name] = oid
            return oid
        if jid not in jur_ids:
            con.execute("INSERT INTO jurisdictions VALUES (?,?,?,?,?,?,?,?,?)", [jid, jname, kind, None, None, None, None, None, "created by import"])
            jur_ids.add(jid)
        if oid not in org_ids:
            con.execute("INSERT INTO organizations VALUES (?,?,?,?,?)", [oid, jname, "local_government", jid, "created by import"])
            org_ids.add(oid)
        aliases[name] = oid
        return oid

    texts = source_text_map()
    checks = {"verified": 0, "skipped_structured": 0, "skipped_no_local_text": 0, "not_found": []}
    event_ids, curated_contracts, linked_contracts = set(), set(), {}
    project_ids = set()

    def check_passage(ev_id, e):
        if any(k in (e.get("locator") or "") for k in STRUCTURED_LOCATORS):
            checks["skipped_structured"] += 1
        elif e["source"] not in texts:
            checks["skipped_no_local_text"] += 1
        elif norm(e["passage"]) in norm(texts[e["source"]]):
            checks["verified"] += 1
        else:
            checks["not_found"].append(f"{ev_id} {e['source']}: {e['passage'][:60]}")

    def insert_event(project_id, ev, link, status, checked):
        if ev["id"] in event_ids:
            raise BuildError(f"duplicate event_id {ev['id']}")
        event_ids.add(ev["id"])
        d, prec = parse_date(ev.get("date"))
        prec = ev.get("date_precision", prec)
        if ev["stage"] == "paid" and ev.get("amount_type") != "payment":
            raise BuildError(f"{ev['id']}: a paid event needs amount_type payment")
        if ev.get("amount_type") == "payment" and ev["stage"] != "paid":
            raise BuildError(f"{ev['id']}: amount_type payment only belongs to a paid event")
        evidence = ev.get("evidence", [])
        if status == "verified" and not evidence:
            raise BuildError(f"{ev['id']}: verified event has no evidence")
        con.execute("INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [
            ev["id"], project_id, ev["stage"], d, prec, ev.get("amount"), ev.get("amount_type"), "USD",
            ev.get("identifier"), parse_date(ev.get("deadline"))[0], parse_date(ev.get("term_start"))[0],
            parse_date(ev.get("term_end"))[0], link, status, checked, ev.get("notes")])
        for role, org in (ev.get("parties") or {}).items():
            if org not in org_ids:
                raise BuildError(f"{ev['id']}: unknown org {org}")
            con.execute("INSERT INTO event_parties VALUES (?,?,?)", [ev["id"], org, role])
        for i, e in enumerate(evidence, 1):
            if e["source"] not in source_ids:
                raise BuildError(f"{ev['id']}: unknown source {e['source']}")
            con.execute("INSERT INTO evidence VALUES (?,?,?,?,?,?,?)", [
                f"{ev['id']}#{i}", ev["id"], e["field"], e["source"], e["passage"], e.get("locator"), e.get("original_value")])
            check_passage(ev["id"], e)

    # curated projects
    for path in sorted(glob.glob(os.path.join(verified_dir, "*.yaml"))):
        name = os.path.basename(path)
        if name in ("reference.yaml", "imports.yaml"):
            continue
        doc = load_yaml(path)
        for pr in doc.get("projects", []):
            if pr["id"] in project_ids:
                raise BuildError(f"duplicate project {pr['id']}")
            project_ids.add(pr["id"])
            con.execute("INSERT INTO projects VALUES (?,?,?,?,?,?,?,?,?,?)", [
                pr["id"], pr["title"], pr["buyer"], pr["product_category"], pr.get("product_description"),
                pr.get("area_value"), pr.get("area_unit"), pr.get("area_source"), "curated", pr.get("notes")])
            sa = pr.get("service_areas")
            if sa:
                for cov in ("full", "partial", "unknown"):
                    for jid in sa.get(cov, []):
                        if jid not in jur_ids:
                            raise BuildError(f"{pr['id']}: unknown jurisdiction {jid}")
                        con.execute("INSERT INTO project_service_areas VALUES (?,?,?,?)", [pr["id"], jid, cov, sa["source"]])
            for ev in pr["events"]:
                insert_event(pr["id"], ev, "documented", "verified", dt.date(2026, 12, 6))
                if ev.get("identifier") and ev["stage"] in ("contracted", "amended"):
                    curated_contracts.add(ev["identifier"])
            for cn, link in (pr.get("link_contracts") or {}).items():
                linked_contracts[cn] = (pr["id"], link)

    # Open Book imports
    imports = load_yaml(os.path.join(verified_dir, "imports.yaml"))
    imported_rows = 0
    for imp in imports.get("openbook", []):
        rows = read_openbook(p(imp["snapshot"]))
        seq = {}
        for row in rows:
            desc, dept = row["DESCRIPTION"], row["DEPARTMENT/FACILITY"]
            if "keep_if_description_matches" in imp and not re.search(imp["keep_if_description_matches"], desc):
                continue
            if "keep_if_department_is" in imp and dept != imp["keep_if_department_is"]:
                continue
            cn = row["CONTRACT NUMBER"]
            if cn in curated_contracts:
                continue  # already carried, with citations, by a curated project
            amended = row["TRANSACTION TYPE"] == "Amendment"
            buyer = ensure_org_from_name(row["VENDOR NAME"]) if imp.get("buyer_from") == "vendor" else imp["buyer"]
            parties = {"buyer": buyer}
            if imp.get("seller"):
                parties["seller"] = imp["seller"]
            if imp.get("vendor_from") == "vendor":
                parties["vendor"] = ensure_org_from_name(row["VENDOR NAME"])
            if cn in linked_contracts:
                project_id, link = linked_contracts[cn]
            else:
                project_id, link = f"ob-{cn.lower()}", "documented"
                if project_id not in project_ids:
                    cat = next(r["category"] for r in imp["product_category_rules"] if re.search(r["match"], desc))
                    con.execute("INSERT INTO projects VALUES (?,?,?,?,?,?,?,?,?,?)", [
                        project_id, f"{row['VENDOR NAME'].title()} / {dept}: {desc}", buyer, cat, desc,
                        None, None, None, "import", f"from {os.path.basename(imp['snapshot'])}"])
                    project_ids.add(project_id)
            seq[cn] = seq.get(cn, 0) + 1
            approved = row["TRANSACTION APPROVED/FILED DATE"]
            ev = {
                "id": f"ob-{cn.lower()}/{'amended' if amended else 'contracted'}-{seq[cn]}",
                "stage": "amended" if amended else "contracted",
                "date": approved,
                "amount": float(row["TRANSACTION AMOUNT"]) if row["TRANSACTION AMOUNT"] not in ("", None) else None,
                "amount_type": "amendment" if amended else "contract_amount",
                "identifier": cn,
                "term_start": row["START DATE"] or None,
                "term_end": row["END DATE"] or None,
                "parties": parties,
                "notes": f"Open Book {row['TRANSACTION TYPE']}: {desc}. Date is the approved/filed date.",
                "evidence": [{"field": "amount", "source": imp["source"],
                              "passage": " | ".join(row[k] for k in ("VENDOR NAME", "DEPARTMENT/FACILITY", "CONTRACT NUMBER", "TRANSACTION AMOUNT", "START DATE", "END DATE", "DESCRIPTION", "TRANSACTION APPROVED/FILED DATE")),
                              "locator": f"Open Book CSV row ({os.path.basename(imp['snapshot'])})"}],
            }
            insert_event(project_id, ev, link, "verified", parse_date(imp["checked"])[0])
            imported_rows += 1

    # integrity checks
    orphans = con.execute("""SELECT count(*) FROM events e LEFT JOIN projects p USING (project_id) WHERE p.project_id IS NULL""").fetchone()[0]
    if orphans:
        raise BuildError(f"{orphans} events without a project")
    bad_village = con.execute("""SELECT count(*) FROM jurisdictions v JOIN jurisdictions t ON v.contained_in_id = t.jurisdiction_id
                                 WHERE v.kind='village' AND (t.kind <> 'town' OR v.county_id <> t.county_id)""").fetchone()[0]
    if bad_village:
        raise BuildError("a village is contained in something other than a town in its county")
    if checks["not_found"]:
        raise BuildError("passages not found in their sources:\n  " + "\n  ".join(checks["not_found"]))

    counts = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in (
        "source_documents", "jurisdictions", "organizations", "projects", "project_service_areas",
        "events", "event_parties", "evidence", "coverage", "searches", "leads", "contracts", "comparable_prices")}

    if export:
        out = p("build", "export")
        os.makedirs(out, exist_ok=True)
        for t in ("jurisdictions", "organizations", "source_documents", "projects", "project_service_areas",
                  "events", "event_parties", "evidence", "coverage", "contracts"):
            con.execute(f"COPY (SELECT * FROM {t} ORDER BY ALL) TO '{os.path.join(out, t + '.parquet')}' (FORMAT parquet)")
    con.close()

    if verbose:
        print("built", os.path.relpath(db_path, ROOT))
        for k, v in counts.items():
            print(f"  {k:24s} {v}")
        print(f"  imported Open Book rows  {imported_rows}")
        print(f"  passage checks: {checks['verified']} found in local source text, "
              f"{checks['skipped_structured']} structured (API/CSV) skipped, "
              f"{checks['skipped_no_local_text']} without local text skipped")
    return counts


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=p("build", "warehouse.duckdb"))
    ap.add_argument("--no-export", action="store_true")
    a = ap.parse_args()
    try:
        build(a.db, export=not a.no_export)
    except BuildError as e:
        print("BUILD FAILED:", e, file=sys.stderr)
        sys.exit(1)
