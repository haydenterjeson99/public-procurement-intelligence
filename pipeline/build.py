"""Build the warehouse from committed inputs.

Inputs: schema/schema.sql, registry/*.csv, data/verified/*.yaml, data/snapshots/*.csv,
data/boundaries/ (NYS civil boundaries; Census boundaries for other states), pipeline/states.yaml.
Output: build/warehouse.duckdb, build/export/*.parquet and site/data/*.json (the map's data).

The database is rebuilt from scratch on every run, so running twice gives the same rows.
Run: .venv/bin/python pipeline/build.py [--db PATH] [--no-export]
"""
import argparse, csv, datetime as dt, glob, hashlib, html as html_mod, json, os, re, sys

import duckdb, yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_VERSION = 3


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


def import_title(con, buyer, parties, dept, desc, cn):
    """A readable title for an Open Book row: who bought what, and the contract number."""
    name = lambda oid: con.execute("SELECT name FROM organizations WHERE org_id = ?", [oid]).fetchone()[0]
    if parties.get("vendor"):
        return f"{name(buyer)} contract with {name(parties['vendor'])}: {desc} ({cn})"
    return f"{name(buyer)}: {desc} ({cn})"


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
    """source_id -> extracted text, from eval/sources (via its manifest) and data/text/<source_id>.txt."""
    out = {}
    for path in sorted(glob.glob(p("data", "text", "*.txt"))):
        out[os.path.splitext(os.path.basename(path))[0]] = read_text(path)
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


def excerpt_mismatches(sources, folder=None):
    """Excerpt files whose first line names a saved file other than the one the registry lists for that
    source. It means a source number was used twice (batch 4 reused two of Greene County's)."""
    saved, bad = {s["source_id"]: s.get("sha256_16") for s in sources}, []
    for path in sorted(glob.glob(os.path.join(folder or p("data", "text"), "*.txt"))):
        sid = os.path.splitext(os.path.basename(path))[0]
        with open(path) as f:
            named = re.search(r"/([0-9a-f]{16})\.", f.readline())
        if named and saved.get(sid) and named.group(1) != saved[sid]:
            bad.append(f"{sid}: excerpt from {named.group(1)}, registry has {saved[sid]}")
    return bad


def pdftotext(path):
    """Second reader for PDFs (poppler), used only when pypdf gets nothing. Empty if it is not installed."""
    import shutil, subprocess
    exe = shutil.which("pdftotext") or shutil.which("pdftotext", path="/opt/homebrew/bin:/usr/local/bin")
    if not exe:
        return ""
    return subprocess.run([exe, "-layout", path, "-"], capture_output=True, text=True, errors="ignore").stdout


def extract_text(path):
    ext = os.path.splitext(path)[1].lower()
    try:
        if ext in (".txt", ".csv"):
            return read_text(path)
        if ext == ".pdf":
            import pypdf
            try:
                text = "\n".join((pg.extract_text() or "") for pg in pypdf.PdfReader(path).pages)
            except Exception:  # e.g. a budget saved with print restrictions, which pypdf cannot open here
                text = ""
            return text if text.strip() else pdftotext(path)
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


STRUCTURED_LOCATORS = ("histories", "Open Book", "worksheet", "ledger row")


# ---------- state payment ledgers: one function per state's row layout ----------

def ct_ledger_row(r):
    return {"id": r["payment_id"], "contract": r["contract_number"], "paid": r["payment_description"] == "Paid", "date": r["payment_date"][:10],
            "notes": f"One payment. Payment {r['payment_id']}, state fiscal year {r['fiscal_year']}, coded {r['expense_category']} under {r['department']}.",
            "passage": " | ".join(r[k] for k in ("vendor", "department", "expense_category", "contract_number", "payment_id", "payment_date", "amount", "payment_description"))}


def ma_ledger_row(r):
    """Every row of the Massachusetts spending dataset is money paid out; a payment has one row per account."""
    return {"id": r["base_id"], "contract": r["encumbrance_id"].replace("(CT) ", "", 1), "paid": bool(r.get("payment_id")) and float(r["amount"]) > 0,
            "date": r["date"][:10],
            "notes": f"One ledger row, state budget year {r['budget_fiscal_year']}, paid from {r['appropriation_name']}.",
            "passage": " | ".join(r[k] for k in ("vendor", "department", "appropriation_name", "object_code", "encumbrance_id", "payment_id", "date", "amount"))}


def vt_ledger_row(r):
    """Vermont lists payments by quarter and purpose, with no payment or contract number, so a row is named by its quarter and amount."""
    q, amt = r["qtrending"][:10], f"{float(r['amt']):.2f}"
    return {"id": f"{q}-{amt}", "contract": None, "paid": float(amt) > 0, "date": q,
            "notes": f"Paid in the quarter ending {q}. The state lists the purpose as \"{r['description']}\".",
            "passage": " | ".join(r[k] for k in ("qtrending", "govtunit", "vendor", "description", "account", "amt"))}


LEDGER_FORMATS = {"ct": ct_ledger_row, "ma": ma_ledger_row, "vt": vt_ledger_row}


# ---------- build ----------

KIND_LABEL = {"city": "City of {}", "town": "Town of {}", "village": "Village of {}", "county": "{} County"}


def load_boundaries():
    """Jurisdictions from NYS civil boundaries, with stable IDs.

    IDs are ny-<kind>-<name>. Ten town names repeat across counties; those get the county
    appended (ny-town-franklin-delaware). Returns (rows, within, meta).
    """
    bdir = p("data", "boundaries")
    meta = json.loads(read_text(os.path.join(bdir, "meta.json")))
    vintage = f"{meta['publication_date']} (retrieved {meta['retrieved_on']})"
    feats = {k: json.loads(read_text(os.path.join(bdir, k + ".geojson")))["features"]
             for k in ("counties", "cities_towns", "villages")}
    rows, within = [], []
    county_id = {}
    for f in feats["counties"]:
        pr = f["properties"]
        jid = f"ny-county-{slug(pr['NAME'])}"
        county_id[pr["NAME"]] = jid
        name = "St. Lawrence County" if pr["NAME"] == "St Lawrence" else f"{pr['NAME']} County"
        rows.append({"id": jid, "name": name, "kind": "county", "county": None, "contained_in": None,
                     "fips": pr["FIPS_CODE"], "layer": "Counties Shoreline", "swis": pr["SWIS"]})
    town_names = [f["properties"]["NAME"] for f in feats["cities_towns"] if f["properties"]["MUNI_TYPE"] == "town"]
    dup = {n for n in town_names if town_names.count(n) > 1}
    town_id = {}  # (county name, town name) -> id
    for f in feats["cities_towns"]:
        pr = f["properties"]
        kind = pr["MUNI_TYPE"]
        counties = [c.strip() for c in pr["COUNTY"].split(",")]
        jid = f"ny-{kind}-{slug(pr['NAME'])}"
        if kind == "town" and pr["NAME"] in dup:
            jid += "-" + slug(counties[0])
        if kind == "town":
            town_id[(counties[0], pr["NAME"])] = jid
        name = "New York City" if jid == "ny-city-new-york" else KIND_LABEL[kind].format(pr["NAME"])
        rows.append({"id": jid, "name": name, "kind": kind,
                     "county": None if len(counties) > 1 and jid == "ny-city-new-york" else county_id[counties[0]],
                     "contained_in": None, "fips": pr["FIPS_CODE"], "layer": "Cities Towns", "swis": pr["SWIS"]})
        for c in counties:
            within.append((jid, county_id[c]))
    for f in feats["villages"]:
        pr = f["properties"]
        jid = f"ny-village-{slug(pr['NAME'])}"
        counties = [c.strip() for c in pr["COUNTY"].split(",")]
        towns = []
        for t in [t.strip() for t in pr["TOWN"].split(",") if t.strip()]:
            tid = next((town_id[(c, t)] for c in counties if (c, t) in town_id), None)
            if tid is None:
                raise BuildError(f"village {pr['NAME']}: town {t} not found in {counties}")
            towns.append(tid)
        rows.append({"id": jid, "name": KIND_LABEL["village"].format(pr["NAME"]), "kind": "village",
                     "county": county_id[counties[0]], "contained_in": towns[0] if towns else None,
                     "fips": pr["FIPS_CODE"], "layer": "Villages", "swis": pr["SWIS"]})
        within += [(jid, t) for t in towns] + [(jid, county_id[c]) for c in counties]
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise BuildError("boundary IDs are not unique")
    for r in rows:
        r["vintage"] = vintage
        r["state"] = "ny"
        r["boundary_source"] = f"NYS Civil Boundaries, {r['layer']} layer, SWIS {r['swis']}"
    return rows, within, meta


def states():
    """pipeline/states.yaml: every state on the opening map, in order."""
    return load_yaml(p("pipeline", "states.yaml"))["region"]


def inside(pt, geom):
    """Is a point inside a GeoJSON polygon or multipolygon (even-odd rule)?"""
    x, y, hit = pt[0], pt[1], False
    for poly in ([geom["coordinates"]] if geom["type"] == "Polygon" else geom["coordinates"]):
        for ring in poly:
            for (x1, y1), (x2, y2) in zip(ring, ring[1:]):
                if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                    hit = not hit
    return hit


def load_census_places(st):
    """Places of a state outside New York from Census boundaries (tools/fetch_census_boundaries.py).

    Level 1 is top_kind in pipeline/states.yaml (planning region in Connecticut, county in Massachusetts),
    level 2 the town. A town that shares its limits with a city or borough (FUNCSTAT C or F) is listed
    once, under the city or borough's kind. A city or borough that is
    only part of a town is listed inside that town, found by comparing shapes.
    Returns (rows, within, meta, features), with rows and features in the same order.
    """
    bdir = p("data", "boundaries", st)
    meta = json.loads(read_text(os.path.join(bdir, "meta.json")))
    vintage = f"{meta['publication_date']} (retrieved {meta['retrieved_on']})"
    layer = {k: json.loads(read_text(os.path.join(bdir, k + ".geojson")))["features"] for k in ("counties", "subdivisions", "places")}
    rows, within, feats, region = [], [], [], {}
    top = states()[st]["top_kind"]

    def add(f, jid, name, kind, county, contained):
        pr = f["properties"]
        rows.append({"id": jid, "name": name, "kind": kind, "county": county, "contained_in": contained, "fips": pr["GEOID"],
                     "vintage": vintage, "state": st, "boundary_source": f"US Census Bureau generalized boundaries, GEOID {pr['GEOID']}"})
        feats.append(f)

    for f in layer["counties"]:
        pr = f["properties"]
        region[pr["COUNTY"]] = f"{st}-{'region' if top == 'planning_region' else top}-{slug(pr['BASENAME'])}"
        add(f, region[pr["COUNTY"]], pr["NAME"], top, None, None)
    if states()[st].get("flat"):
        # New Jersey and Pennsylvania: every city, borough, town, township and village is its own municipality
        # and none lies inside another, so the subdivisions file is the whole list. Names that repeat across
        # counties carry the county in their name and ID. In Pennsylvania 12 of them are one borough or city
        # that crosses a county line: the Census lists the part in each county, and so does this map.
        layer["subdivisions"] = [f for f in layer["subdivisions"] if f["properties"]["BASENAME"] != "County subdivisions not defined"]
        subs = [f["properties"] for f in layer["subdivisions"]]
        whole = [(f["properties"]["BASENAME"], f["properties"]["LSADC"]) for f in layer["places"]]
        parts = [(pr["BASENAME"], pr["LSADC"]) for pr in subs]
        county_name = {f["properties"]["COUNTY"]: f["properties"]["BASENAME"] for f in layer["counties"]}
        kinds = {"21": "borough", "25": "city", "43": "town", "44": "township", "47": "village", "37": "municipality", "00": "borough"}
        seen = [(pr["BASENAME"], kinds[pr["LSADC"]]) for pr in subs]
        for f in layer["subdivisions"]:
            pr = f["properties"]
            kind, b = kinds[pr["LSADC"]], pr["BASENAME"]
            twin = seen.count((b, kind)) > 1
            jid = f"{st}-{kind}-{slug(b)}" + (f"-{slug(county_name[pr['COUNTY']])}" if twin else "")
            name = b if pr["LSADC"] == "00" else "City of Orange Township" if b == "City of Orange" else f"{kind.capitalize()} of {b}"
            key = (b, pr["LSADC"])
            part = "part in " if st == "pa" and pr["FUNCSTAT"] == "F" and whole.count(key) < parts.count(key) else ""
            add(f, jid, name + (f" ({part}{county_name[pr['COUNTY']]} County)" if twin else ""), kind, region[pr["COUNTY"]], None)
            within.append((jid, region[pr["COUNTY"]]))
        ids = [r["id"] for r in rows]
        if len(ids) != len(set(ids)):
            raise BuildError(f"{st}: boundary IDs are not unique")
        return rows, within, meta, feats
    base = lambda pr: pr["BASENAME"].replace(" city (balance)", "")
    place_kind = lambda pr: next((k for k in ("borough", "village") if pr["NAME"].endswith(k)), "city")
    label = {"city": "City of {}", "borough": "Borough of {}", "town": "Town of {}", "village": "Village of {}"}
    shared = {pr["BASENAME"] for pr in (f["properties"] for f in layer["subdivisions"]) if pr["FUNCSTAT"] in ("C", "F")}
    by_base = {base(f["properties"]): place_kind(f["properties"]) for f in layer["places"]}
    # 14 Massachusetts cities keep "Town" in their legal name ("Barnstable Town city" in Census files).
    title = lambda kind, b: f"Town of {b[:-5]} (city government)" if kind == "city" and b.endswith(" Town") else label[kind].format(b)
    ident = lambda b: slug(b[:-5] if b.endswith(" Town") else b)
    towns = []
    for f in layer["subdivisions"]:
        pr = f["properties"]
        if pr["BASENAME"] in shared and pr["BASENAME"] not in by_base:
            raise BuildError(f"{st}: {pr['NAME']} shares its limits with a city that is not in the places file")
        # Vermont has a city and a separate town with the same name (Barre, Newport, Rutland, St. Albans), so the
        # name alone does not decide. Its gores and one grant have no town government.
        kind = "gore" if pr["LSADC"] in ("31", "32") else by_base[pr["BASENAME"]] if pr["FUNCSTAT"] in ("C", "F") else "town"
        jid = f"{st}-{kind}-{ident(pr['BASENAME'])}"
        add(f, jid, pr["NAME"].replace(" gore", " Gore").replace(" grant", " Grant") if kind == "gore" else title(kind, pr["BASENAME"]), kind, region[pr["COUNTY"]], None)
        within.append((jid, region[pr["COUNTY"]]))
        towns.append((jid, region[pr["COUNTY"]], f["geometry"]))
    for f in layer["places"]:
        pr = f["properties"]
        if base(pr) in shared and place_kind(pr) != "village":
            continue
        g = f["geometry"]
        ring = (g["coordinates"] if g["type"] == "Polygon" else g["coordinates"][0])[0]
        votes = {}
        for pt in ring:
            for jid, reg, geom in towns:
                if inside(pt, geom):
                    votes[(jid, reg)] = votes.get((jid, reg), 0) + 1
        if not votes:
            raise BuildError(f"{st}: no town found around {pr['NAME']}")
        town, reg = max(votes, key=votes.get)
        kind = place_kind(pr)
        jid = f"{st}-{kind}-{slug(pr['BASENAME'])}"
        add(f, jid, label[kind].format(pr["BASENAME"]), kind, reg, town)
        within += [(jid, town), (jid, reg)]
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise BuildError(f"{st}: boundary IDs are not unique")
    return rows, within, meta, feats


LEDGER_TABLES = {  # record type -> (table, id column)
    "source": ("source_documents", "source_id"),
    "organization": ("organizations", "org_id"),
    "project": ("projects", "project_id"),
    "event": ("events", "event_id"),
    "lead": ("leads", "lead_id"),
}


def read_merges():
    mpath = p("data", "verified", "merges.yaml")
    return (load_yaml(mpath).get("merges") or []) if os.path.exists(mpath) else []


def insert_merges(con):
    con.execute("CREATE TABLE merges (record_type VARCHAR, record_id VARCHAR, merged_into_type VARCHAR, "
                "merged_into_id VARCHAR, merged_on DATE, reason VARCHAR)")
    for m in read_merges():
        (ft, fid), (tt, tid) = m["from"].split(" ", 1), m["to"].split(" ", 1)
        con.execute("INSERT INTO merges VALUES (?,?,?,?,?,?)", [ft, fid, tt, tid, m.get("date"), m.get("reason")])


def check_ledger(con, write, path=None):
    """The database only grows. data/ledger.csv lists every record ID the build has ever loaded.
    A listed ID that is missing now stops the build: hide it from the site (data/verified/site.yaml)
    or correct it in place, but never delete it. An ID may leave the live tables only by a merge listed in
    data/verified/merges.yaml whose target exists. New IDs are appended with today's date."""
    path = path or p("data", "ledger.csv")
    ledger = read_csv(path) if os.path.exists(path) else []
    known = {(r["record_type"], r["record_id"]) for r in ledger}
    current = set()
    for rtype, (table, col) in LEDGER_TABLES.items():
        current |= {(rtype, r[0]) for r in con.execute(f"SELECT {col} FROM {table}").fetchall()}
    merged = {}
    for m in read_merges():
        (ft, fid), (tt, tid) = m["from"].split(" ", 1), m["to"].split(" ", 1)
        if (tt, tid) not in current:
            raise BuildError(f"merges.yaml: target {m['to']} of {m['from']} is not in the database")
        merged[(ft, fid)] = (tt, tid)
    missing = sorted(known - current - set(merged))
    if missing:
        raise BuildError("records in data/ledger.csv are missing from the database (the database never shrinks; "
                         "hide them in data/verified/site.yaml instead):\n  " + "\n  ".join(f"{t} {i}" for t, i in missing))
    new = sorted(current - known)
    if write and new:
        today = dt.date.today().isoformat()
        with open(path, "a" if ledger else "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if not ledger:
                w.writerow(["record_type", "record_id", "first_seen"])
            w.writerows([t, i, today] for t, i in new)
    return len(new) if write else 0


EXPORT_TABLES = ("jurisdictions", "jurisdiction_within", "organizations", "source_documents", "projects",
                 "project_service_areas", "events", "event_parties", "evidence", "coverage", "searches", "leads", "contracts", "merges")


def export_csv(con):
    """Write every table as CSV to data/export/, committed so the database can be read on GitHub."""
    out = p("data", "export")
    os.makedirs(out, exist_ok=True)
    for t in EXPORT_TABLES:
        con.execute(f"COPY (SELECT * FROM {t} ORDER BY ALL) TO '{os.path.join(out, t + '.csv')}' (HEADER, DELIMITER ',')")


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
    if excerpt_mismatches(sources):
        raise BuildError("excerpt files that belong to another source:\n  " + "\n  ".join(excerpt_mismatches(sources)))
    source_ids = set()
    for s in sources:
        if s["source_id"] in source_ids:
            raise BuildError(f"duplicate source_id {s['source_id']}")
        source_ids.add(s["source_id"])
        needs_ocr = "OCR" in (s["format"] or "")
        con.execute("INSERT INTO source_documents VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", [
            s["source_id"], s["jurisdiction"], s["publisher"], s["source_type"], s["title"], s["url"],
            s["date_checked"] or None, s["access_method"], s["robots_txt"], s["format"], s["sha256_16"] or None,
            needs_ocr, s["notes"], s["state"]])
        con.execute("INSERT INTO retrievals VALUES (?,?,?)", [s["source_id"], s["date_checked"] or None, s["sha256_16"] or None])
    for r in read_csv(p("registry", "searches.csv")):
        con.execute("INSERT INTO searches VALUES (?,?,?,?,?,?,?)", list(r.values()))
    for r in read_csv(p("registry", "leads.csv")):
        con.execute("INSERT INTO leads VALUES (?,?,?,?,?,?,?,?,?)", list(r.values()))

    # reference data
    ref = load_yaml(os.path.join(verified_dir, "reference.yaml"))
    jur_ids, org_ids = set(), set()
    boundaries, within, _ = load_boundaries()
    within = [(a, w, "NYS Civil Boundaries") for a, w in within]
    live = {k: v for k, v in states().items() if v["live"]}
    for st in live:
        if st != "ny":
            rows, wi, _, _ = load_census_places(st)
            boundaries += rows
            within += [(a, w, "US Census Bureau boundaries") for a, w in wi]
    bound = {b["id"]: b for b in boundaries}
    curated = {j["id"]: j for j in ref["jurisdictions"]}
    for jid, j in curated.items():
        if j["kind"] == "state":
            continue
        b = bound.get(jid)
        if b is None:
            raise BuildError(f"jurisdiction {jid} is not in the boundary files")
        if b["kind"] != j["kind"] or (j.get("county") and b["county"] != j["county"]) \
                or (j.get("contained_in") and b["contained_in"] != j["contained_in"]):
            raise BuildError(f"jurisdiction {jid} disagrees with the boundary files")
    for st, s in live.items():
        con.execute("INSERT INTO jurisdictions VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [f"{st}-state", s["full_name"], "state", None, None, s["fips"], None, None, curated.get(f"{st}-state", {}).get("notes"), st])
        jur_ids.add(f"{st}-state")
    for b in boundaries:
        j = curated.get(b["id"], {})
        con.execute("INSERT INTO jurisdictions VALUES (?,?,?,?,?,?,?,?,?,?)", [
            b["id"], j.get("name", b["name"]), b["kind"], b["county"], b["contained_in"], b["fips"],
            b["boundary_source"], b["vintage"], j.get("notes"), b["state"]])
        jur_ids.add(b["id"])
    con.executemany("INSERT INTO jurisdiction_within VALUES (?,?,?)", within)
    for o in ref["organizations"]:
        con.execute("INSERT INTO organizations VALUES (?,?,?,?,?,?)", [o["id"], o["name"], o["kind"], o.get("jurisdiction"), o.get("notes"), o.get("state")])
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
                con.execute("INSERT INTO organizations VALUES (?,?,?,?,?,NULL)", [oid, name.title(), "other", None, "created by import"])
                org_ids.add(oid)
            aliases[name] = oid
            return oid
        if jid not in jur_ids:
            con.execute("INSERT INTO jurisdictions VALUES (?,?,?,?,?,?,?,?,?,?)", [jid, jname, kind, None, None, None, None, None, "created by import", "ny"])
            jur_ids.add(jid)
        if oid not in org_ids:
            con.execute("INSERT INTO organizations VALUES (?,?,?,?,?,NULL)", [oid, jname, "local_government", jid, "created by import"])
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
        link = ev.get("link", link)  # a curated event can say its tie to the project is inferred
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
        if name in ("reference.yaml", "imports.yaml", "site.yaml", "merges.yaml"):
            continue
        doc = load_yaml(path)
        checked = doc.get("checked") or dt.date(2026, 12, 6)  # files before 2026-12-21 carry no date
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
                insert_event(pr["id"], ev, "documented", "verified", checked)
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
                        project_id, import_title(con, buyer, parties, dept, desc, cn), buyer, cat, desc,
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

    # Open Book "Spending to Date" on ITS vendor contracts: cumulative payments, one paid event each
    for sp in imports.get("openbook_spending", []):
        html_text = read_text(p(sp["snapshot"]))
        flat = re.sub(r"\s+", " ", html_mod.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", html_text))))
        m = re.search(r"(\S[^$]*? " + re.escape(sp["contract"]) + r") (\$[\d,.]+) (\$[\d,.]+) (\d\d/\d\d/\d{4}) (\d\d/\d\d/\d{4})", flat)
        if not m:
            raise BuildError(f"{sp['snapshot']}: no row for {sp['contract']}")
        row = con.execute("SELECT DISTINCT project_id FROM events WHERE identifier = ? AND stage = 'contracted'", [sp["contract"]]).fetchall()
        if len(row) != 1:
            raise BuildError(f"spending for {sp['contract']}: expected one project with that contract, found {len(row)}")
        spent = float(m.group(3).replace("$", "").replace(",", ""))
        row_text = m.group(0)
        start = row_text.rfind("Office of Information Technology Services")
        passage = row_text[start:] if start >= 0 else " ".join(row_text.split()[-6:])
        insert_event(row[0][0], {
            "id": f"{row[0][0]}/spending-to-date-{sp['checked']}", "stage": "paid", "date": sp["checked"],
            "amount": spent, "amount_type": "payment", "identifier": sp["contract"],
            "parties": {"buyer": sp["payer"], "vendor": sp["payee"]},
            "notes": f"Cumulative state payments on the contract as of {sp['checked']} (Open Book Spending to Date). A running total, not one payment.",
            "evidence": [{"field": "amount", "source": sp["source"], "passage": passage,
                          "locator": f"Open Book results page, saved as {os.path.basename(sp['snapshot'])}",
                          "original_value": m.group(3)}]},
            "documented", "verified", parse_date(sp["checked"])[0])

    # single payments from a state's own ledger: one paid event per row, tied by contract number
    for lp in imports.get("ledger_payments", []):
        rows = json.loads(read_text(p(lp["snapshot"])))
        money = "amt" if lp.get("format") == "vt" else "amount"
        total = round(sum(float(r[money]) for r in rows), 2)
        if len(rows) != lp["expect_payments"] or total != lp["expect_total"]:
            raise BuildError(f"{lp['snapshot']}: {len(rows)} payments, {total}; expected {lp['expect_payments']}, {lp['expect_total']}")
        if lp["project"] not in project_ids:
            raise BuildError(f"{lp['snapshot']}: no project {lp['project']}")
        for r in rows:
            row = LEDGER_FORMATS[lp.get("format", "ct")](r)
            if row["contract"] != lp.get("contract") or not row["paid"]:
                raise BuildError(f"{lp['snapshot']}: payment {row['id']} is not a paid row of {lp.get('contract') or lp['project']}")
            insert_event(lp["project"], {
                "id": f"{lp['project']}/payment-{row['id']}", "stage": "paid", "date": row["date"],
                "amount": float(r[money]), "amount_type": "payment", "identifier": lp.get("contract"),
                "parties": {"buyer": lp["payers"][r["govtunit"]] if "payers" in lp else lp["payer"], "vendor": lp["payee"]}, "notes": row["notes"],
                "evidence": [{"field": "amount", "source": lp["source"], "passage": row["passage"],
                              "locator": f"ledger row ({os.path.basename(lp['snapshot'])})", "original_value": r[money]}]},
                lp.get("link", "documented"), "verified", parse_date(lp["checked"])[0])

    # integrity checks
    homeless = con.execute("SELECT project_id FROM project_states WHERE state IS NULL").fetchall()
    if homeless:
        raise BuildError(f"purchases whose buyer has no state: {', '.join(r[0] for r in homeless)}")
    orphans = con.execute("""SELECT count(*) FROM events e LEFT JOIN projects p USING (project_id) WHERE p.project_id IS NULL""").fetchone()[0]
    if orphans:
        raise BuildError(f"{orphans} events without a project")
    bad_village = con.execute("""SELECT count(*) FROM jurisdictions v JOIN jurisdictions t ON v.contained_in_id = t.jurisdiction_id
                                 WHERE v.kind IN ('village','borough') AND (t.kind NOT IN ('town', CASE WHEN v.kind = 'borough' THEN 'city' ELSE 'town' END) OR NOT EXISTS (
                                     SELECT 1 FROM jurisdiction_within w WHERE w.jurisdiction_id = v.jurisdiction_id
                                     AND w.within_id = t.county_id))""").fetchone()[0]
    if bad_village:
        raise BuildError("a village is contained in something other than a town in its county, or a borough in something other than a town or city in its region")
    if checks["not_found"]:
        raise BuildError("passages not found in their sources:\n  " + "\n  ".join(checks["not_found"]))

    counts = {t: con.execute(f"SELECT count(*) FROM {t}").fetchone()[0] for t in (
        "source_documents", "jurisdictions", "jurisdiction_within", "organizations", "projects", "project_service_areas",
        "events", "event_parties", "evidence", "coverage", "searches", "leads", "contracts", "comparable_prices")}

    insert_merges(con)
    ledger_new = check_ledger(con, verified_dir == p("data", "verified") and export)

    if export:
        out = p("build", "export")
        os.makedirs(out, exist_ok=True)
        for t in ("jurisdictions", "jurisdiction_within", "organizations", "source_documents", "projects", "project_service_areas",
                  "events", "event_parties", "evidence", "coverage", "contracts"):
            con.execute(f"COPY (SELECT * FROM {t} ORDER BY ALL) TO '{os.path.join(out, t + '.parquet')}' (FORMAT parquet)")
    if export and verified_dir == p("data", "verified"):
        export_csv(con)
    con.close()
    if export:
        import site_data
        site_data.export(db_path)

    if verbose:
        print("built", os.path.relpath(db_path, ROOT))
        for k, v in counts.items():
            print(f"  {k:24s} {v}")
        print(f"  imported Open Book rows  {imported_rows}")
        print(f"  ledger: {ledger_new} new record IDs added to data/ledger.csv")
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
