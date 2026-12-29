"""Write the map's data files from the warehouse.

Output: site/data/records.json (records, coverage, summaries), site/data/region.json (outlines of
every state on the opening map) and site/data/boundaries/<state>.json (places keyed by jurisdiction
ID, one file per live state so a visitor downloads only the states they open). Called by build.py; can also run alone:
.venv/bin/python pipeline/site_data.py
"""
import datetime as dt, decimal, json, os, re, sys

import duckdb
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import queries  # noqa: E402

STATUS_LABEL = {"reviewed": "Reviewed", "partial": "Partly reviewed", "blocked": "Blocked by site rules",
                "not_started": "Not started"}
TOP_KINDS = ("county", "planning_region")
BLOCKED_NEXT_NY = "The county's own site blocks automated access: read it by hand, or use state records (Open Book)"
BLOCKED_NEXT = "Its own site blocks automated access: read it by hand, or use the state's payment ledger"
# Open Book result page for one ITS contract (agency code OFT01). Checked 2026-12-06 for X000827 and C000567.
OPENBOOK_CONTRACT = ("https://wwe2.osc.state.ny.us/transparency/contracts/contractresults.cfm?a=OFT01&ac=&v=&vo=B&cn={}"
                     "&c=-1&selOrigDateChoiceOperator=0&txtOrigFromDate=&txtOrigToDate=&selCTDateChoice=0"
                     "&selCTDateChoiceOperator=0&txtCTFromDate=&txtCTToDate=&selContractAmountChoice=0"
                     "&txtContractAmount1=&txtContractAmount2=&b=Search")


def plain(v):
    if isinstance(v, decimal.Decimal):
        return float(v)
    if isinstance(v, (dt.date, dt.datetime)):
        return v.isoformat()
    return v


def rows(con, sql, params=()):
    rel = con.execute(sql, params)
    cols = [d[0] for d in rel.description]
    return [{c: plain(v) for c, v in zip(cols, r)} for r in rel.fetchall()]


def coverage_label(kind, cov_rows, unreviewed_top):
    statuses = {c["status"] for c in cov_rows}
    if "reviewed" in statuses:
        return "Reviewed"
    if "partial" in statuses:
        return "Partly reviewed"
    if "blocked" in statuses:
        return "Blocked by site rules"
    if kind in TOP_KINDS:
        return unreviewed_top
    return "Not reviewed"


def payment_note_ledger(con, st):
    """States whose ledger lists single payments: count and add them, per contract."""
    paid = con.execute("""SELECT e.identifier, count(*), sum(e.amount), min(e.event_date), max(e.event_date), bool_or(e.link = 'inferred'), any_value(p.title) FROM events e JOIN projects p USING (project_id)
                          JOIN project_states s USING (project_id) WHERE e.stage = 'paid' AND s.state = ? AND e.event_id LIKE '%/payment-%'
                          GROUP BY e.identifier, CASE WHEN e.identifier IS NULL THEN e.project_id END ORDER BY e.identifier, 6 DESC, 7""", [st]).fetchall()
    local = [r[0] for r in con.execute("""SELECT DISTINCT o.name FROM events e JOIN projects p USING (project_id) JOIN organizations o ON o.org_id = p.buyer_org_id
                 JOIN project_states s USING (project_id) WHERE e.stage = 'paid' AND s.state = ? AND e.event_id NOT LIKE '%/payment-%' ORDER BY 1""", [st]).fetchall()]
    if not paid and local:
        return (f"No state payment record has been found. Spending was found in local records for: {', '.join(local)}. "
                "Every other amount is an estimate, authorization or contract amount, as labeled.")
    if not paid:
        return "No payment record has been found."
    found = "; ".join(f"{'contract ' + r[0] if r[0] else r[6]}: {r[1]} payment{'' if r[1] == 1 else 's'}, ${float(r[2]):,.2f} in all, {r[3]} to {r[4]}" for r in paid)
    if any(r[5] for r in paid):
        found += "; a contract is tied to a flight by company, accounts and dates where no document names both"
    also = f" Payments were also found in the published payment files of: {', '.join(local)}." if local else ""
    return (f"Payment records found in the state's own ledger ({found}).{also} Every other amount is an estimate, "
            "authorization or contract amount, as labeled.")


def payment_note(con):
    paid = con.execute("""SELECT e.identifier, e.amount, e.event_date, o.name FROM events e
                          JOIN projects p USING (project_id) JOIN organizations o ON o.org_id = p.buyer_org_id
                          JOIN project_states s USING (project_id)
                          WHERE e.stage = 'paid' AND s.state = 'ny' ORDER BY e.identifier""").fetchall()
    if not paid:
        return "No payment record has been found. Amounts are estimates, authorizations or contract ceilings as labeled, never payments."
    its = "NYS Office of Information Technology Services"
    state = "; ".join(f"{r[0]}: ${float(r[1]):,.2f} paid to date as of {r[2]}" for r in paid if r[3] == its)
    local = sorted({r[3] for r in paid if r[3] != its})
    return (f"Payment records found: the state's cumulative payments on its imagery contracts ({state}, Open Book). "
            + (f"Spending records were also found for {' and '.join(local)}, from their own budget or finance reports. " if local
               else "No payment by a county or city has been found. ")
            + "Every other amount is an estimate, authorization or contract ceiling, as labeled.")


REPO = "https://github.com/haydenterjeson99/public-procurement-intelligence"
TABLE_NOTES = {
    "projects": "One purchase, followed across every document that mentions it.",
    "events": "One step of a purchase: planned, budgeted, bid, approved, awarded, contracted, amended or paid.",
    "evidence": "The exact passage in a source document behind each fact.",
    "contracts": "Each contract once, with the original amount and amendments kept apart.",
    "event_parties": "Who did what in each step: buyer, seller, vendor, contributor.",
    "organizations": "Governments, state agencies and companies.",
    "source_documents": "Every document or dataset checked, with its link and the date it was checked.",
    "coverage": "What has been searched for each place, and what is still missing.",
    "leads": "Questions the records raise that are not answered yet.",
    "searches": "Every search run, including the ones that found nothing.",
    "project_service_areas": "The places a purchase covers, kept apart from who paid.",
    "jurisdictions": "Every county, city, town and village in New York, every planning region, town, city and borough in Connecticut, every county, city and town in Massachusetts, every county and municipality in New Jersey and Pennsylvania, and every county, city, town, village and gore in Vermont, from public boundary files.",
    "jurisdiction_within": "Which towns and counties each place lies in.",
    "merges": "Records folded into another record (the only way an ID leaves the live tables), with the reason.",
}


def database_meta(con, hidden_projects, hidden_events):
    tables = [{"name": t, "rows": con.execute(f"SELECT count(*) FROM {t}").fetchone()[0], "note": n,
               "csv": f"{REPO}/blob/main/data/export/{t}.csv"} for t, n in TABLE_NOTES.items()]
    first = con.execute("SELECT count(*) FROM events").fetchone()[0]
    return {"repo": REPO, "tables": tables, "hidden_projects": hidden_projects, "hidden_events": hidden_events,
            "all_events": first}


def export(db_path, out_dir=None, site_yaml=None):
    out_dir = out_dir or os.path.join(ROOT, "site", "data")
    os.makedirs(out_dir, exist_ok=True)
    con = duckdb.connect(db_path, read_only=True)

    jur = {j["jurisdiction_id"]: j for j in rows(con, "SELECT * FROM jurisdictions ORDER BY jurisdiction_id")}
    within = {}
    for w in rows(con, "SELECT * FROM jurisdiction_within ORDER BY ALL"):
        within.setdefault(w["jurisdiction_id"], []).append(w["within_id"])
    orgs = {o["org_id"]: o for o in rows(con, "SELECT * FROM organizations")}
    sources = {s["source_id"]: {k: s[k] for k in ("title", "url", "publisher", "date_checked", "format", "needs_ocr")}
               for s in rows(con, "SELECT * FROM source_documents")}

    events = rows(con, "SELECT * FROM events WHERE status = 'verified' ORDER BY project_id, event_date NULLS LAST, event_id")
    evidence = {}
    for e in rows(con, "SELECT * FROM evidence ORDER BY evidence_id"):
        evidence.setdefault(e["event_id"], []).append(
            {k: e[k] for k in ("field", "source_id", "passage", "locator", "original_value")})
    parties = {}
    for p in rows(con, "SELECT * FROM event_parties ORDER BY ALL"):
        parties.setdefault(p["event_id"], []).append({"org": orgs[p["org_id"]]["name"], "org_id": p["org_id"], "role": p["role"]})
    areas = {}
    for a in rows(con, "SELECT * FROM project_service_areas ORDER BY ALL"):
        areas.setdefault(a["project_id"], []).append(
            {"jurisdiction": a["jurisdiction_id"], "coverage": a["coverage"], "source_id": a["source_id"]})
    contracts = {}
    for c in rows(con, "SELECT * FROM contracts ORDER BY term_start, contract_number"):
        contracts.setdefault(c["project_id"], []).append(c)

    with open(site_yaml or os.path.join(ROOT, "data", "verified", "site.yaml")) as f:
        hide = yaml.safe_load(f) or {}
    hidden_projects = {h["id"] for h in hide.get("hide_projects") or []}
    hidden_events = {h["id"] for h in hide.get("hide_events") or []}
    known_p = {r[0] for r in con.execute("SELECT project_id FROM projects").fetchall()}
    known_e = {e["event_id"] for e in events}
    unknown = sorted((hidden_projects - known_p) | (hidden_events - known_e))
    if unknown:
        raise RuntimeError(f"site.yaml hides records that are not in the database: {', '.join(unknown)}")
    events = [e for e in events if e["event_id"] not in hidden_events]

    state_of = dict(con.execute("SELECT project_id, state FROM project_states").fetchall())
    projects = {}
    for pr in rows(con, "SELECT * FROM projects ORDER BY project_id"):
        if pr["project_id"] in hidden_projects:
            continue
        buyer = orgs[pr["buyer_org_id"]]
        evs = []
        for e in events:
            if e["project_id"] != pr["project_id"]:
                continue
            ev, pts = evidence.get(e["event_id"], []), parties.get(e["event_id"], [])
            from_openbook = any("osc.state.ny.us" in sources[v["source_id"]]["url"] for v in ev)
            its = any(pt["org_id"] == "org-nys-its" for pt in pts)
            ob = OPENBOOK_CONTRACT.format(e["identifier"]) if from_openbook and its and e["identifier"] \
                and re.fullmatch(r"[A-Z]\d{6}", e["identifier"]) else None
            evs.append(dict(e, evidence=ev, parties=pts, openbook_url=ob,
                            single_payment=e["stage"] == "paid" and ("/payment-" in e["event_id"] or e["event_id"].startswith("spr-nearmap/")),
                            revenue=e["stage"] == "budgeted" and "expected revenue" in (e["notes"] or "").lower(),
                            committed=e["stage"] == "budgeted" and "actual obligations" in (e["notes"] or "").lower()))
        projects[pr["project_id"]] = {
            "state": state_of[pr["project_id"]],
            "title": pr["title"], "buyer": buyer["name"], "buyer_jurisdiction": buyer["jurisdiction_id"],
            "product_category": pr["product_category"], "product_description": pr["product_description"],
            "origin": pr["origin"], "notes": pr["notes"],
            "area": None if pr["area_value"] is None else {"value": pr["area_value"], "unit": pr["area_unit"]},
            "service_areas": areas.get(pr["project_id"], []),
            "contracts": [{"number": c["contract_number"], "original": c["original_amount"],
                           "amendments": c["amendment_amount"], "term_start": c["term_start"], "term_end": c["term_end"]}
                          for c in contracts.get(pr["project_id"], [])],
            "paid_found": any(e["stage"] == "paid" for e in evs),
            "events": evs,
        }

    cov = {}
    for c in rows(con, "SELECT * FROM coverage ORDER BY ALL"):
        cov.setdefault(c["jurisdiction_id"], []).append(c)
    leads = rows(con, "SELECT * FROM leads WHERE status = 'open' ORDER BY lead_id")

    def leads_for(jid):
        name, st = jur[jid]["name"], jur[jid]["state"]
        return [l for l in leads if l["state"] == st and l["jurisdiction"] and (l["jurisdiction"] == name or l["jurisdiction"].startswith(name + " "))]

    import build as B
    region = B.states()
    places = {}
    for jid, j in jur.items():
        st = region[j["state"]]
        buyer_of = [pid for pid, p in projects.items() if p["buyer_jurisdiction"] == jid]
        area_of = [pid for pid, p in projects.items() if any(a["jurisdiction"] == jid for a in p["service_areas"])]
        gov = {oid for oid, o in orgs.items() if o["jurisdiction_id"] == jid}
        contributor_of = [pid for pid, p in projects.items()
                          if any(pt["role"] == "contributor" and pt["org_id"] in gov for e in p["events"] for pt in e["parties"])]
        cr = cov.get(jid, [])
        ls = leads_for(jid)
        if cr and all(c["status"] == "blocked" for c in cr):  # one closed portal does not close the county
            nxt = BLOCKED_NEXT_NY if j["state"] == "ny" else BLOCKED_NEXT
        elif ls:
            nxt = "; ".join(f"{l['lead_id']}: {l['next_source']}" for l in ls)
        else:
            nxt = st["next_top"] if j["kind"] in TOP_KINDS else st["next_place"]
        places[jid] = {
            "state": j["state"], "name": j["name"], "kind": j["kind"], "county": j["county_id"], "contained_in": j["contained_in_id"],
            "within": within.get(jid, []), "notes": j["notes"],
            "coverage_label": coverage_label(j["kind"], cr, st["unreviewed_top"]),
            "coverage": [{k: c[k] for k in ("source_type", "date_from", "date_to", "last_success", "status", "gaps")} for c in cr],
            "leads": [{k: l[k] for k in ("lead_id", "question", "next_source", "foil_only", "status")} for l in ls],
            "next_source": nxt,
            "buyer_of": buyer_of, "service_area_of": area_of, "contributor_of": contributor_of,
        }

    summaries = queries.run_all(con)
    for res in summaries.values():
        res["rows"] = [[plain(v) for v in r] for r in res["rows"]]
    open_solicitations = rows(con, "SELECT * FROM open_solicitations ORDER BY deadline")
    last_checked = con.execute("SELECT max(last_checked) FROM events").fetchone()[0]
    meta_states, shapes = {}, {}
    count = lambda sql, st: con.execute(sql, [st]).fetchone()[0]
    for st, s in region.items():
        if not s["live"]:
            meta_states[st] = {"name": s["name"], "live": False}
            continue
        if st == "ny":
            brows, _, bmeta = B.load_boundaries()
            feats = []
            for layer in ("counties", "cities_towns", "villages"):
                with open(os.path.join(ROOT, "data", "boundaries", layer + ".geojson")) as f:
                    feats += json.load(f)["features"]
            shown = {"publisher": "NYS GIS Clearinghouse, Civil Boundaries Program", "url": bmeta["clearinghouse"]}
        else:
            brows, _, bmeta, feats = B.load_census_places(st)
            shown = {"publisher": bmeta["publisher"], "url": bmeta["url"]}
        if len(feats) != len(brows):
            raise RuntimeError(f"{st}: boundary features and IDs are out of step")
        shapes[st] = {"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {"id": r["id"], "kind": r["kind"]}, "geometry": f["geometry"]}
            for r, f in zip(brows, feats)]}
        mine = [p for p in projects.values() if p["state"] == st]
        meta_states[st] = dict({k: v for k, v in s.items() if k not in ("next_top", "next_place", "unreviewed_top")},
            boundaries=dict(shown, **{k: bmeta[k] for k in ("publication_date", "retrieved_on", "use_limitation")}),
            payment_note=payment_note(con) if st == "ny" else payment_note_ledger(con, st),
            counts={"projects": len(mine), "verified_events": sum(len(p["events"]) for p in mine),
                    "contracts": count("SELECT count(*) FROM contracts WHERE state = ?", st),
                    "sources": count("SELECT count(*) FROM source_documents WHERE state = ?", st)})

    records = {
        "meta": {
            "last_checked": plain(last_checked),
            "states": meta_states,
            "counts": {"projects": len(projects), "verified_events": len(events),
                       "contracts": sum(len(v) for v in contracts.values()), "sources": len(sources)},
            "database": database_meta(con, len(hidden_projects), len(hidden_events)),
        },
        "places": places, "projects": projects, "sources": sources,
        "summaries": summaries, "open_solicitations": open_solicitations,
    }
    with open(os.path.join(out_dir, "records.json"), "w") as f:
        json.dump(records, f, indent=None, separators=(",", ":"), sort_keys=True)

    os.makedirs(os.path.join(out_dir, "boundaries"), exist_ok=True)
    for st, fc in shapes.items():
        with open(os.path.join(out_dir, "boundaries", st + ".json"), "w") as f:
            json.dump(fc, f, separators=(",", ":"))
    with open(os.path.join(ROOT, "data", "boundaries", "region.geojson")) as f:
        outline = {ft["properties"]["GEOID"]: ft["geometry"] for ft in json.load(f)["features"]}
    with open(os.path.join(out_dir, "region.json"), "w") as f:
        json.dump({"type": "FeatureCollection", "features": [
            {"type": "Feature", "properties": {"id": st, "kind": "region_state"}, "geometry": outline[s["fips"]]}
            for st, s in region.items()]}, f, separators=(",", ":"))
    con.close()
    return records


if __name__ == "__main__":
    r = export(os.path.join(ROOT, "build", "warehouse.duckdb"))
    print("site data:", r["meta"]["counts"], "places", len(r["places"]))
