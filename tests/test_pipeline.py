"""Pipeline tests. Run: .venv/bin/python -m unittest discover -s tests -v

Synthetic fixtures live only in these tests. They are written to temporary directories and
built into temporary databases with export off, so they never reach build/ or published files.
"""
import json, os, shutil, sys, tempfile, textwrap, unittest
from unittest import mock

import duckdb
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import build as B  # noqa: E402

FIXTURE_SOURCE = "S-NYS-002"  # a registry source with no local text copy, so passage checks skip it


_SHARED = {}


def shared_db():
    """One build of the real data, reused by read-only tests."""
    if "db" not in _SHARED:
        _SHARED["dir"] = tempfile.mkdtemp()
        _SHARED["db"] = os.path.join(_SHARED["dir"], "shared.duckdb")
        B.build(_SHARED["db"], export=False, verbose=False)
    return _SHARED["db"]


def tearDownModule():
    if "dir" in _SHARED:
        shutil.rmtree(_SHARED["dir"])


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.verified = os.path.join(self.tmp, "verified")
        shutil.copytree(os.path.join(ROOT, "data", "verified"), self.verified)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def add_fixture(self, name, body):
        with open(os.path.join(self.verified, name), "w") as f:
            f.write(textwrap.dedent(body))

    def run_build(self, name="w.duckdb"):
        db = os.path.join(self.tmp, name)
        counts = B.build(db, export=False, verbose=False, verified_dir=self.verified)
        return db, counts


class TestRealData(Base):
    def test_two_runs_give_identical_counts(self):
        _, a = self.run_build("a.duckdb")
        _, b = self.run_build("b.duckdb")
        self.assertEqual(a, b)

    def test_award_counted_once_across_documents(self):
        # X000827 is in the curated Albany record and in the Open Book snapshot.
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        rows = con.execute("SELECT original_amount FROM contracts WHERE contract_number='X000827'").fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(float(rows[0][0]), 41000.0)

    def test_amendments_kept_apart_from_original(self):
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        orig, amend = con.execute(
            "SELECT original_amount, amendment_amount FROM contracts WHERE contract_number='C000567'").fetchone()
        self.assertEqual(float(orig), 7000000.0)
        self.assertEqual(float(amend), 580000.0)

    def test_no_payment_without_payment_record(self):
        # Paid events come only from spending records: Open Book "Spending to Date" pages (the state
        # paying its vendor) and, since batch 2, the Dutchess County capital expenditure report
        # (S-DUT-003, "Expenditures to Date"). Batch 5 adds four "Actual" figures for Madison County's budget
        # account named Pictometry, and batch 6 three Nearmap rows from Springfield's payment files. Batch 9 adds five yearly
        # "Actual Amount" figures for Carbon County, Pennsylvania's aerial photography budget line, tied to its agreements by inference,
        # and one payment that a Blair County resolution says was already made. No award, approval or contract has been turned into a
        # payment. Batch 10 adds three payment totals from Philadelphia's contract lists and two "Actual" figures from Perry County,
        # Pennsylvania's budgets. Philadelphia's "Actual Obligations" are money committed, so they are not payments. A new kind of payment record must be added here on purpose.
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        paid = con.execute("""SELECT e.event_id, e.amount_type, s.title, s.source_id FROM events e
                              JOIN evidence v USING (event_id) JOIN source_documents s USING (source_id)
                              WHERE e.stage = 'paid' AND v.field = 'amount'""").fetchall()
        single = [r for r in paid if "/payment-" in r[0]]  # ledger payments have their own test below
        paid = [r for r in paid if r not in single]
        self.assertEqual({r[3] for r in single}, {"S-CTS-001", "S-MAS-001", "S-VTS-001"})
        self.assertEqual(len(paid), 21)
        for event_id, amount_type, title, source_id in paid:
            self.assertEqual(amount_type, "payment")
            self.assertTrue("Spending to Date" in title or source_id in ("S-DUT-003", "S-MAD-001", "S-MAD-004", "S-MAD-005", "S-MAD-006", "S-SPR-001", "S-SPR-002", "S-SPR-003", "S-CRB-003", "S-CRB-004", "S-CRB-005", "S-CRB-006", "S-BLA-001", "S-PHL-001", "S-PHL-003", "S-PHL-005", "S-PRY-004", "S-PRY-005"), event_id)
        county_paid = con.execute("""SELECT e.event_id FROM events e JOIN projects p USING (project_id)
                                     WHERE e.stage = 'paid' AND e.event_id NOT LIKE 'mad-%/spent-20__' AND e.event_id NOT LIKE 'spr-nearmap/spent-20__' AND e.event_id NOT LIKE 'crb-%/spent-20__' AND p.buyer_org_id NOT IN ('org-nys-its', 'org-ct-opm', 'org-ma-eotss', 'org-ma-ago', 'org-vt-ads') ORDER BY 1""").fetchall()
        self.assertEqual(county_paid, [("bla-pictometry-connect/paid-by-2018-07-24",), ("dut-2020-orthophotography/spent-to-date-2020-08-31",),
                                       ("phl-2012-pictometry/paid",), ("phl-2016-pictometry/paid-2017",), ("phl-2016-pictometry/paid-2020",),
                                       ("pry-2022-pictometry/paid-2023",), ("pry-2025-pictometry/paid-2025",)])
        # a state with local spending records must not say that none was found
        pa_note = json.load(open(os.path.join(ROOT, "site", "data", "records.json")))["meta"]["states"]["pa"]["payment_note"]
        self.assertIn("Perry County (Pennsylvania)", pa_note)
        self.assertNotIn("No payment record has been found", pa_note)
        shown = {e["event_id"]: e for p in json.load(open(os.path.join(ROOT, "site", "data", "records.json")))["projects"].values() for e in p["events"] if e["event_id"].startswith("phl-2024")}
        self.assertTrue(shown["phl-2024-pictometry/committed-2025-water"]["committed"])
        self.assertTrue(shown["phl-2024-pictometry/pgw-share"]["revenue"])
        # money Philadelphia committed is never shown as paid
        self.assertEqual(con.execute("SELECT DISTINCT stage FROM events WHERE event_id LIKE 'phl-%/committed-%'").fetchall(), [("budgeted",)])
        self.assertEqual(con.execute("SELECT link FROM events WHERE event_id LIKE 'pry-%/paid-%'").fetchall(), [("inferred",)] * 2)
        # Carbon's budget names no company, so those five must say the tie is inferred and name no vendor
        carbon = con.execute("""SELECT link, (SELECT count(*) FROM event_parties y WHERE y.event_id = e.event_id AND y.role = 'vendor')
                                FROM events e WHERE e.stage = 'paid' AND e.event_id LIKE 'crb-%'""").fetchall()
        self.assertEqual(carbon, [("inferred", 0)] * 5)
        # spending does not change contract amounts
        self.assertEqual(float(con.execute("SELECT original_amount + amendment_amount FROM contracts WHERE contract_number='C000567'").fetchone()[0]), 7580000.0)

    def test_every_place_comes_from_civil_boundaries(self):
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        counts = {}
        for st, kind, n in con.execute("SELECT state, kind, count(*) FROM jurisdictions GROUP BY ALL").fetchall():
            counts.setdefault(st, {})[kind] = n
        self.assertEqual(counts["ny"], {"state": 1, "county": 62, "city": 62, "town": 933, "village": 532})
        # 169 Connecticut towns: 149 on their own, 20 that share their limits with a city or borough
        self.assertEqual(counts["ct"], {"state": 1, "planning_region": 9, "town": 149, "city": 20, "borough": 10})
        # 351 Massachusetts cities and towns; 58 have a city government, 14 of them still named "Town of"
        self.assertEqual(counts["ma"], {"state": 1, "county": 14, "city": 58, "town": 293})
        # New Jersey's 564 municipalities
        self.assertEqual(counts["nj"], {"state": 1, "county": 21, "borough": 253, "city": 52, "town": 15, "township": 241, "village": 3})
        # Vermont: 237 organized towns and 5 without a government, 10 cities, 4 gores and grants
        self.assertEqual(counts["vt"], {"state": 1, "county": 14, "city": 10, "town": 242, "village": 30, "gore": 4})
        # Pennsylvania: 12 boroughs and cities cross a county line, so each of those is two places here
        self.assertEqual(counts["pa"], {"state": 1, "county": 67, "borough": 963, "city": 56, "town": 1, "township": 1545, "municipality": 6})
        self.assertEqual(con.execute("SELECT count(*) FROM jurisdictions WHERE state = 'pa' AND name LIKE '%(part in %'").fetchone()[0], 24)
        self.assertEqual(con.execute("SELECT name FROM jurisdictions WHERE jurisdiction_id = 'ma-city-barnstable'").fetchone()[0],
                         "Town of Barnstable (city government)")
        missing = con.execute("SELECT count(*) FROM jurisdictions WHERE kind <> 'state' AND boundary_source IS NULL").fetchone()[0]
        self.assertEqual(missing, 0)

    def test_ledger_payments_match_the_contract_reports(self):
        # The state's yearly contract reports print the total paid by each June 30. The payments
        # copied from the ledger must add up to the same figures.
        con = duckdb.connect(shared_db(), read_only=True)
        for day, printed in (("2023-06-30", 1462814), ("2024-06-30", 2331778), ("2025-06-30", 2592995), ("2026-06-30", 4611414)):
            total = con.execute("""SELECT sum(amount) FROM events WHERE identifier = '23OPM0266AA' AND stage = 'paid'
                                   AND event_date <= CAST(? AS DATE)""", [day]).fetchone()[0]
            self.assertAlmostEqual(float(total), printed, delta=1)

    def test_vermont_payments_name_the_agency_that_paid(self):
        # The Commerce agency ran Vermont's photo program until 2018, then the Agency of Digital Services.
        con = duckdb.connect(shared_db(), read_only=True)
        rows = con.execute("""SELECT x.org_id, count(*), sum(e.amount), min(e.event_date), max(e.event_date) FROM events e
                              JOIN event_parties x ON x.event_id = e.event_id AND x.role = 'buyer'
                              WHERE e.event_id LIKE 'vt-%/payment-%' GROUP BY 1 ORDER BY 1""").fetchall()
        self.assertEqual([(r[0], r[1], float(r[2])) for r in rows], [("org-vt-accd", 5, 155352.34), ("org-vt-ads", 34, 2710070.6)])
        self.assertLess(rows[0][4], rows[1][3])
        # The ledger names the photo program and not the five-year plan, so photo payments say they are placed by inference.
        links = con.execute("SELECT DISTINCT project_id, link FROM events WHERE event_id LIKE 'vt-20%-orthophotos/payment-%' ORDER BY 1").fetchall()
        self.assertEqual(links, [("vt-2016-orthophotos", "inferred"), ("vt-2021-orthophotos", "inferred")])

    def test_massachusetts_flight_payments_are_marked_inferred(self):
        # No document prints an NV5 contract reference beside a flight, so those payments must say so.
        con = duckdb.connect(shared_db(), read_only=True)
        rows = {r[0]: r[1:] for r in con.execute("""SELECT identifier, link, count(*), sum(amount) FROM events
                                                   WHERE stage = 'paid' AND project_id LIKE 'ma-%' GROUP BY ALL""").fetchall()}
        self.assertEqual({k: (v[0], v[1], float(v[2])) for k, v in rows.items()}, {
            "2023NV5GEOSPATIAL661": ("inferred", 8, 553712.55), "2025NV5GEOSPATIA3361": ("inferred", 9, 669472.10),
            "25NEARMAPGEODATAGOVT": ("documented", 1, 25000.0), "27NEARMAPGEODATAGOVT": ("documented", 1, 10100.0)})

    def test_states_are_never_mixed(self):
        con = duckdb.connect(shared_db(), read_only=True)
        self.assertEqual(con.execute("SELECT count(*) FROM project_states WHERE state IS NULL").fetchone()[0], 0)
        self.assertEqual({r[0] for r in con.execute("SELECT DISTINCT state FROM contracts").fetchall()}, {"ny", "ct", "ma", "vt", "pa"})
        crossed = con.execute("""SELECT count(*) FROM jurisdictions a JOIN jurisdiction_within w USING (jurisdiction_id)
                                 JOIN jurisdictions b ON b.jurisdiction_id = w.within_id WHERE a.state <> b.state""").fetchone()[0]
        self.assertEqual(crossed, 0)

    def test_connecticut_borough_lies_in_its_town(self):
        con = duckdb.connect(shared_db(), read_only=True)
        got = dict(con.execute("""SELECT jurisdiction_id, contained_in_id FROM jurisdictions
                                  WHERE state = 'ct' AND contained_in_id IS NOT NULL""").fetchall())
        self.assertEqual(got["ct-borough-stonington"], "ct-town-stonington")
        self.assertEqual(got["ct-city-groton"], "ct-town-groton")
        self.assertEqual(got["ct-borough-woodmont"], "ct-city-milford")
        self.assertEqual(len(got), 10)

    def test_village_spanning_two_towns(self):
        # Ballston Spa lies in the towns of Ballston and Milton (overlapping geographies).
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        towns = {r[0] for r in con.execute("""SELECT within_id FROM jurisdiction_within
                                              WHERE jurisdiction_id = 'ny-village-ballston-spa' AND within_id LIKE 'ny-town-%'""").fetchall()}
        self.assertEqual(towns, {"ny-town-ballston", "ny-town-milton"})

    def test_closed_solicitations_from_contract_reporter(self):
        # Rockland's two bids are recorded with their deadlines but are not open after them.
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        rows = con.execute("""SELECT identifier, deadline FROM events WHERE project_id LIKE 'rck-%' AND stage = 'solicited' ORDER BY deadline""").fetchall()
        self.assertEqual([str(r[1]) for r in rows], ["2026-10-29", "2026-11-23"])
        still_open = con.execute("SELECT count(*) FROM open_solicitations WHERE project_id LIKE 'rck-%' AND deadline < DATE '2026-12-06'").fetchone()[0]
        self.assertEqual(still_open, 0)

    def test_area_without_contract_price_gives_no_unit_price(self):
        # Erie documents its area, but $811,668 is an authorization ceiling, not a contract price.
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        self.assertEqual(con.execute("SELECT area_value FROM projects WHERE project_id='erie-2026-ortho-oblique'").fetchone()[0], 1060)
        self.assertEqual(con.execute("SELECT count(*) FROM comparable_prices").fetchone()[0], 0)

    def test_every_verified_event_has_evidence(self):
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        n = con.execute("""SELECT count(*) FROM events e WHERE status='verified'
                           AND NOT EXISTS (SELECT 1 FROM evidence v WHERE v.event_id=e.event_id)""").fetchone()[0]
        self.assertEqual(n, 0)

    def test_village_inside_its_town(self):
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        town = con.execute("SELECT contained_in_id FROM jurisdictions WHERE jurisdiction_id='ny-village-menands'").fetchone()[0]
        self.assertEqual(town, "ny-town-colonie")
        # A purchase covering the village also falls inside the town's area.
        n = con.execute("""SELECT count(*) FROM project_service_areas psa JOIN jurisdictions j USING (jurisdiction_id)
                           WHERE j.contained_in_id='ny-town-colonie' AND psa.project_id='alb-2024-ortho-upgrade'""").fetchone()[0]
        self.assertEqual(n, 1)

    def test_buyer_and_service_area_are_separate(self):
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        buyer = con.execute("SELECT buyer_org_id FROM projects WHERE project_id='alb-2024-ortho-upgrade'").fetchone()[0]
        self.assertEqual(buyer, "org-albany-county")
        areas = {r[0] for r in con.execute("SELECT jurisdiction_id FROM project_service_areas WHERE project_id='alb-2024-ortho-upgrade'").fetchall()}
        self.assertIn("ny-town-bethlehem", areas)
        self.assertNotIn("ny-county-albany", areas)

    def test_no_unit_price_without_documented_area(self):
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        self.assertEqual(con.execute("SELECT count(*) FROM comparable_prices").fetchone()[0], 0)

    def test_inferred_contract_link_is_labeled(self):
        db = shared_db()
        con = duckdb.connect(db, read_only=True)
        link = con.execute("SELECT link FROM events WHERE identifier='X000738'").fetchone()[0]
        self.assertEqual(link, "inferred")


class TestFixtures(Base):
    def test_missing_amount_is_allowed_and_stays_null(self):
        self.add_fixture("test-missing.yaml", f"""
            projects:
              - id: test-missing-amount
                title: test
                buyer: org-albany-county
                product_category: orthoimagery
                events:
                  - id: test-missing-amount/approved
                    stage: approved
                    date: 2025-01-01
                    parties: {{buyer: org-albany-county}}
                    evidence: [{{field: stage, source: {FIXTURE_SOURCE}, passage: "approved"}}]
            """)
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        self.assertIsNone(con.execute("SELECT amount FROM events WHERE event_id='test-missing-amount/approved'").fetchone()[0])

    def test_paid_event_needs_payment_amount_type(self):
        self.add_fixture("test-paid.yaml", f"""
            projects:
              - id: test-paid
                title: test
                buyer: org-albany-county
                product_category: orthoimagery
                events:
                  - id: test-paid/paid
                    stage: paid
                    amount: 100
                    amount_type: contract_amount
                    parties: {{buyer: org-albany-county}}
                    evidence: [{{field: amount, source: {FIXTURE_SOURCE}, passage: "x"}}]
            """)
        with self.assertRaises(B.BuildError):
            self.run_build()

    def test_verified_event_without_evidence_fails(self):
        self.add_fixture("test-noev.yaml", """
            projects:
              - id: test-noev
                title: test
                buyer: org-albany-county
                product_category: orthoimagery
                events:
                  - {id: test-noev/approved, stage: approved, amount: 5, amount_type: authorization_ceiling}
            """)
        with self.assertRaises(B.BuildError):
            self.run_build()

    def test_duplicate_document_entry_fails(self):
        # The same event entered twice (for example from a duplicate document) must not double count.
        body = f"""
            projects:
              - id: test-dup-{{n}}
                title: test
                buyer: org-albany-county
                product_category: orthoimagery
                events:
                  - id: test-dup/approved
                    stage: approved
                    amount: 5
                    amount_type: authorization_ceiling
                    evidence: [{{{{field: amount, source: {FIXTURE_SOURCE}, passage: "x"}}}}]
            """
        self.add_fixture("test-dup1.yaml", body.format(n=1))
        self.add_fixture("test-dup2.yaml", body.format(n=2))
        with self.assertRaises(B.BuildError):
            self.run_build()

    def test_wrong_passage_is_caught(self):
        # S-WAR-003 has a local text copy, so a made-up passage must fail the check.
        self.add_fixture("test-passage.yaml", """
            projects:
              - id: test-passage
                title: test
                buyer: org-warren-county
                product_category: orthoimagery
                events:
                  - id: test-passage/approved
                    stage: approved
                    amount: 99999
                    amount_type: authorization_ceiling
                    evidence: [{field: amount, source: S-WAR-003, passage: "not to exceed Ninety-Nine Thousand Dollars"}]
            """)
        with self.assertRaises(B.BuildError):
            self.run_build()

    def test_closed_solicitation_is_not_open(self):
        self.add_fixture("test-solicit.yaml", f"""
            projects:
              - id: test-solicit
                title: test
                buyer: org-albany-county
                product_category: orthoimagery
                events:
                  - id: test-solicit/closed
                    stage: solicited
                    date: 2024-01-05
                    deadline: 2024-02-01
                    evidence: [{{field: deadline, source: {FIXTURE_SOURCE}, passage: "x"}}]
                  - id: test-solicit/open
                    stage: solicited
                    date: 2026-12-01
                    deadline: 2099-01-01
                    evidence: [{{field: deadline, source: {FIXTURE_SOURCE}, passage: "x"}}]
            """)
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        ids = {r[0] for r in con.execute("SELECT event_id FROM open_solicitations").fetchall()}
        self.assertEqual(ids, {"test-solicit/open"})


if __name__ == "__main__":
    unittest.main()


class TestExcerptFiles(unittest.TestCase):
    def test_reused_source_number_is_caught(self):
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "S-X-001.txt"), "w") as f:
                f.write("# S-X-001: a budget, eval/runs/x/raw/aaaaaaaaaaaaaaaa.pdf\ntext\n")
            right = [{"source_id": "S-X-001", "sha256_16": "aaaaaaaaaaaaaaaa"}]
            wrong = [{"source_id": "S-X-001", "sha256_16": "bbbbbbbbbbbbbbbb"}]
            self.assertEqual(B.excerpt_mismatches(right, d), [])
            self.assertEqual(len(B.excerpt_mismatches(wrong, d)), 1)


class TestBoundaryChecks(Base):
    def test_curated_place_that_disagrees_with_boundaries_fails(self):
        path = os.path.join(self.verified, "reference.yaml")
        with open(path) as f:
            text = f.read()
        with open(path, "w") as f:
            f.write(text.replace("contained_in: ny-town-colonie", "contained_in: ny-town-bethlehem"))
        with self.assertRaises(B.BuildError):
            self.run_build()


class TestDatabaseOnlyGrows(Base):
    def test_removed_record_stops_the_build(self):
        os.remove(os.path.join(self.verified, "rockland-county.yaml"))
        with self.assertRaises(B.BuildError) as cm:
            self.run_build()
        self.assertIn("never shrinks", str(cm.exception))

    def test_merge_needs_an_existing_target(self):
        # patched, not written to data/verified/merges.yaml: other tests read that file at the same time
        bad = [{**m, "to": "project no-such-project"} if m["to"] == "project cor-2022-ortho-upgrade" else m for m in B.read_merges()]
        self.assertIn("project no-such-project", [m["to"] for m in bad])
        with mock.patch.object(B, "read_merges", return_value=bad), self.assertRaises(B.BuildError) as cm:
            self.run_build()
        self.assertIn("merges.yaml", str(cm.exception))

    def test_new_records_are_added_to_the_ledger(self):
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        ledger = os.path.join(self.tmp, "ledger.csv")
        with open(ledger, "w") as f:
            f.write("record_type,record_id,first_seen\n")
        self.assertGreater(B.check_ledger(con, True, ledger), 100)
        self.assertEqual(B.check_ledger(con, True, ledger), 0)
        con.close()

    def test_hidden_project_stays_in_database_but_leaves_the_site(self):
        import site_data
        db, _ = self.run_build()
        hide = os.path.join(self.tmp, "site.yaml")
        with open(hide, "w") as f:
            f.write("hide_projects:\n  - {id: ob-x000452, reason: test}\nhide_events: []\n")
        rec = site_data.export(db, out_dir=self.tmp, site_yaml=hide)
        self.assertNotIn("ob-x000452", rec["projects"])
        self.assertEqual(rec["meta"]["database"]["hidden_projects"], 1)
        con = duckdb.connect(db, read_only=True)
        self.assertEqual(con.execute("SELECT count(*) FROM projects WHERE project_id='ob-x000452'").fetchone()[0], 1)
        con.close()

    def test_hiding_an_unknown_record_fails(self):
        import site_data
        db, _ = self.run_build()
        hide = os.path.join(self.tmp, "site.yaml")
        with open(hide, "w") as f:
            f.write("hide_projects:\n  - {id: no-such-project, reason: test}\n")
        with self.assertRaises(RuntimeError):
            site_data.export(db, out_dir=self.tmp, site_yaml=hide)


class TestSiteData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import site_data
        cls.out = tempfile.mkdtemp()
        cls.records = site_data.export(shared_db(), out_dir=cls.out)
        import json
        cls.boundaries = {}
        for st in ("ny", "ct", "ma", "nj", "vt", "pa"):
            with open(os.path.join(cls.out, "boundaries", st + ".json")) as f:
                cls.boundaries[st] = json.load(f)
        with open(os.path.join(cls.out, "region.json")) as f:
            cls.region = json.load(f)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.out)

    def test_county_to_municipality_drilldown(self):
        places = self.records["places"]
        in_albany = {pid for pid, p in places.items() if "ny-county-albany" in p["within"]}
        self.assertIn("ny-town-bethlehem", in_albany)
        self.assertIn("ny-city-albany", in_albany)
        self.assertIn("ny-village-menands", in_albany)
        self.assertIn("ny-town-colonie", places["ny-village-menands"]["within"])

    def test_empty_state_for_unreviewed_county(self):
        # Any New York county with no coverage row, so reviewing one more county does not break this test.
        with open(os.path.join(ROOT, "data", "verified", "reference.yaml")) as f:
            reviewed = {c["jurisdiction"] for c in yaml.safe_load(f)["coverage"]}
        h = next(p for pid, p in sorted(self.records["places"].items())
                 if p["state"] == "ny" and p["kind"] == "county" and pid not in reviewed and not p["buyer_of"])
        self.assertEqual(h["buyer_of"], [])
        self.assertEqual(h["service_area_of"], [])
        self.assertEqual(h["coverage_label"], "Not reviewed (statewide Open Book list only)")
        self.assertTrue(h["next_source"])

    def test_buyer_and_service_area_shown_apart(self):
        places = self.records["places"]
        self.assertIn("alb-2024-ortho-upgrade", places["ny-county-albany"]["buyer_of"])
        self.assertNotIn("alb-2024-ortho-upgrade", places["ny-town-bethlehem"]["buyer_of"])
        self.assertIn("alb-2024-ortho-upgrade", places["ny-town-bethlehem"]["service_area_of"])
        self.assertIn("alb-2021-ortho-upgrade", places["ny-town-bethlehem"]["contributor_of"])

    def test_contract_listed_once_on_the_site(self):
        hits = [c for p in self.records["projects"].values() for c in p["contracts"] if c["number"] == "X000827"]
        self.assertEqual(len(hits), 1)

    def test_every_displayed_event_links_to_a_known_source(self):
        for p in self.records["projects"].values():
            for e in p["events"]:
                self.assertTrue(e["evidence"], e["event_id"])
                for v in e["evidence"]:
                    self.assertTrue(self.records["sources"][v["source_id"]]["url"].startswith("https://"))

    def test_no_open_bid_without_dated_source(self):
        self.assertEqual(self.records["open_solicitations"], [])
        self.assertEqual(self.records["summaries"]["upcoming_deadlines"]["rows"], [])

    def test_boundaries_have_one_shape_per_place(self):
        for st, n in (("ny", 1589), ("ct", 188), ("ma", 365), ("nj", 585), ("vt", 300), ("pa", 2638)):
            ids = [f["properties"]["id"] for f in self.boundaries[st]["features"]]
            self.assertEqual(len(ids), len(set(ids)))
            self.assertEqual(len(ids), n)
            places = {pid for pid, p in self.records["places"].items() if p["state"] == st and p["kind"] != "state"}
            self.assertEqual(set(ids), places)

    def test_regional_groups_count_under_their_home_state(self):
        # A planning commission governs no single place, so its purchase must still land in one state's totals.
        for pid in ("dvrpc-2025-imagery", "sepa-2017-pictometry"):
            pr = self.records["projects"][pid]
            self.assertEqual((pr["state"], pr["buyer_jurisdiction"]), ("pa", None))
        self.assertIn("dvrpc-2025-imagery", self.records["places"]["nj-county-gloucester"]["service_area_of"])

    def test_opening_map_shows_every_state_and_which_are_started(self):
        self.assertEqual([f["properties"]["id"] for f in self.region["features"]], list(self.records["meta"]["states"]))
        self.assertEqual({k for k, s in self.records["meta"]["states"].items() if s["live"]}, {"ny", "ct", "ma", "nj", "vt", "pa"})

    def test_same_name_in_two_states_keeps_its_own_records(self):
        # Greenwich is a town in both states; an open question about one must not show on the other.
        places = self.records["places"]
        self.assertEqual(places["ny-town-greenwich"]["name"], places["ct-town-greenwich"]["name"])
        # an answered question stays in the database and leaves the page
        adams = {l["lead_id"] for l in places["pa-county-adams"]["leads"]}
        self.assertNotIn("L-069", adams)
        self.assertIn("L-075", adams)
        self.assertEqual(places["ny-town-greenwich"]["leads"], [])

    def test_each_state_counts_only_its_own(self):
        for st, s in self.records["meta"]["states"].items():
            if s["live"]:
                mine = [p for p in self.records["projects"].values() if p["state"] == st]
                self.assertEqual(s["counts"]["projects"], len(mine))
                self.assertEqual(s["counts"]["verified_events"], sum(len(p["events"]) for p in mine))
