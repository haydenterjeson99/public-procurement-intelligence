"""Pipeline tests. Run: .venv/bin/python -m unittest discover -s tests -v

Synthetic fixtures live only in these tests. They are written to temporary directories and
built into temporary databases with export off, so they never reach build/ or published files.
"""
import os, shutil, sys, tempfile, textwrap, unittest

import duckdb

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pipeline"))
import build as B  # noqa: E402

FIXTURE_SOURCE = "S-NYS-002"  # a registry source with no local text copy, so passage checks skip it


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
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        rows = con.execute("SELECT original_amount FROM contracts WHERE contract_number='X000827'").fetchall()
        self.assertEqual(len(rows), 1)
        self.assertEqual(float(rows[0][0]), 41000.0)

    def test_amendments_kept_apart_from_original(self):
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        orig, amend = con.execute(
            "SELECT original_amount, amendment_amount FROM contracts WHERE contract_number='C000567'").fetchone()
        self.assertEqual(float(orig), 7000000.0)
        self.assertEqual(float(amend), 580000.0)

    def test_no_payment_without_payment_record(self):
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        self.assertEqual(con.execute("SELECT count(*) FROM events WHERE stage='paid'").fetchone()[0], 0)

    def test_every_verified_event_has_evidence(self):
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        n = con.execute("""SELECT count(*) FROM events e WHERE status='verified'
                           AND NOT EXISTS (SELECT 1 FROM evidence v WHERE v.event_id=e.event_id)""").fetchone()[0]
        self.assertEqual(n, 0)

    def test_village_inside_its_town(self):
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        town = con.execute("SELECT contained_in_id FROM jurisdictions WHERE jurisdiction_id='ny-village-menands'").fetchone()[0]
        self.assertEqual(town, "ny-town-colonie")
        # A purchase covering the village also falls inside the town's area.
        n = con.execute("""SELECT count(*) FROM project_service_areas psa JOIN jurisdictions j USING (jurisdiction_id)
                           WHERE j.contained_in_id='ny-town-colonie' AND psa.project_id='alb-2024-ortho-upgrade'""").fetchone()[0]
        self.assertEqual(n, 1)

    def test_buyer_and_service_area_are_separate(self):
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        buyer = con.execute("SELECT buyer_org_id FROM projects WHERE project_id='alb-2024-ortho-upgrade'").fetchone()[0]
        self.assertEqual(buyer, "org-albany-county")
        areas = {r[0] for r in con.execute("SELECT jurisdiction_id FROM project_service_areas WHERE project_id='alb-2024-ortho-upgrade'").fetchall()}
        self.assertIn("ny-town-bethlehem", areas)
        self.assertNotIn("ny-county-albany", areas)

    def test_no_unit_price_without_documented_area(self):
        db, _ = self.run_build()
        con = duckdb.connect(db, read_only=True)
        self.assertEqual(con.execute("SELECT count(*) FROM comparable_prices").fetchone()[0], 0)

    def test_inferred_contract_link_is_labeled(self):
        db, _ = self.run_build()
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
