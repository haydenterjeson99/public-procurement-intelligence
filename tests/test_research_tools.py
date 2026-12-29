"""Tests for the research tools: fetch.py access rules and score_batch.py checks. No network."""
import json, os, shutil, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import check_ctsource  # noqa: E402
import fetch  # noqa: E402
import score_batch  # noqa: E402
import where_we_are  # noqa: E402


def cached(run, origin, text, status=200):
    os.makedirs(run, exist_ok=True)
    with open(os.path.join(run, "robots.json"), "w") as f:
        json.dump({origin: {"status": status, "text": text, "read": "2026-12-06"}}, f)


class TestFetchRules(unittest.TestCase):
    def setUp(self):
        self.run = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.run)

    def test_site_wide_claudebot_block_refuses(self):
        cached(self.run, "https://a.gov", "User-agent: ClaudeBot\nDisallow: /\n")
        ok, reason, _ = fetch.robots("https://a.gov/page", self.run)
        self.assertFalse(ok)
        self.assertIn("ClaudeBot", reason)

    def test_path_block_refuses_only_that_path(self):
        cached(self.run, "https://a.gov", "User-agent: ClaudeBot\nDisallow: /bids.aspx\n")
        self.assertFalse(fetch.robots("https://a.gov/bids.aspx", self.run)[0])
        self.assertTrue(fetch.robots("https://a.gov/minutes", self.run)[0])

    def test_gptbot_only_block_allows_and_says_so(self):
        cached(self.run, "https://a.gov", "User-agent: GPTBot\nDisallow: /\n")
        ok, reason, _ = fetch.robots("https://a.gov/x", self.run)
        self.assertTrue(ok)
        self.assertIn("GPTBot", reason)

    def test_wildcards_and_longest_match(self):
        r = fetch.Rules("User-agent: Twitterbot\nAllow: /\n\nUser-agent: *\nAllow: /*.pdf\nDisallow: /*?print=\nDisallow: /a$\nDisallow: /b\nAllow: /b/open\n")
        yes = lambda path: r.can_fetch("ClaudeBot", "https://a.gov" + path)
        self.assertFalse(yes("/page?print=1"))
        self.assertFalse(yes("/a"))
        self.assertTrue(yes("/a/more"))
        self.assertFalse(yes("/b/x"))
        self.assertTrue(yes("/b/open/x"))
        only_pdf = fetch.Rules("User-agent: *\nAllow: /*.pdf\nDisallow: /")
        self.assertTrue(only_pdf.can_fetch("ClaudeBot", "https://a.gov/x/minutes.pdf"))
        self.assertFalse(only_pdf.can_fetch("ClaudeBot", "https://a.gov/x/minutes.php"))
        named = fetch.Rules("User-agent: GPTBot\nUser-agent: ClaudeBot\nDisallow: /\n\nUser-agent: *\nAllow: /\nCrawl-delay: 10")
        self.assertFalse(named.can_fetch("ClaudeBot", "https://a.gov/x"))
        self.assertTrue(named.can_fetch("SomethingElse", "https://a.gov/x"))
        self.assertEqual(named.crawl_delay("SomethingElse"), 10)

    def test_refused_front_page_still_reports_allowed_pdfs(self):
        cached(self.run, "https://a.gov", "User-agent: *\nAllow: /*.pdf$\nDisallow: /")
        self.assertFalse(fetch.robots("https://a.gov/", self.run)[0])
        self.assertIn("PDF files on this site are ALLOWED", fetch.pdf_note("https://a.gov/", self.run))
        cached(self.run, "https://b.gov", "User-agent: ClaudeBot\nDisallow: /")
        self.assertEqual(fetch.pdf_note("https://b.gov/", self.run), "")

    def test_old_tls_falls_back_to_curl_and_other_errors_do_not(self):
        import unittest.mock as mock, urllib.error, urllib.request
        req = urllib.request.Request("https://a.gov/x"); req.timeout = 5
        base = "urllib.request.HTTPSHandler.https_open"
        with mock.patch.object(fetch, "curl_response", return_value="via curl") as c:
            with mock.patch(base, side_effect=urllib.error.URLError("[SSL: TLSV1_ALERT_PROTOCOL_VERSION]")):
                self.assertEqual(fetch.NewerTLS().https_open(req), "via curl")
            with mock.patch(base, side_effect=urllib.error.URLError("CERTIFICATE_VERIFY_FAILED")):
                self.assertRaises(urllib.error.URLError, fetch.NewerTLS().https_open, req)
            self.assertEqual(c.call_count, 1)

    def test_403_on_robots_is_a_refusal(self):
        cached(self.run, "https://a.gov", "", status=403)
        self.assertFalse(fetch.robots("https://a.gov/x", self.run)[0])

    def test_server_error_on_robots_stays_out_and_is_asked_again(self):
        cached(self.run, "https://a.gov", "", 503)
        self.assertFalse(fetch.robots("https://a.gov/x", self.run)[0])
        with open(os.path.join(self.run, "robots.json")) as f:
            self.assertNotIn("https://a.gov", json.load(f))

    def test_missing_robots_allows(self):
        cached(self.run, "https://a.gov", "", status=404)
        self.assertTrue(fetch.robots("https://a.gov/x", self.run)[0])

    def test_crawl_delay_is_read(self):
        cached(self.run, "https://a.gov", "User-agent: *\nCrawl-delay: 10\n")
        self.assertEqual(fetch.robots("https://a.gov/x", self.run)[2], 10.0)


class TestScoreBatch(unittest.TestCase):
    def test_saved_file_type_follows_the_bytes(self):
        self.assertEqual(fetch.true_ext(".pdf", b"<!doctype html><p>Page not found"), ".html")
        self.assertEqual(fetch.true_ext(".html", b"%PDF-1.7 minutes"), ".pdf")
        self.assertEqual(fetch.true_ext(".html", b"PK\x03\x04....word/document.xml"), ".docx")
        self.assertEqual(fetch.true_ext(".html", b"II*\x00scan"), ".tif")
        self.assertEqual(fetch.true_ext(".html", b"<html>agenda"), ".html")

    def test_scoring_twice_replaces_the_batch_rows(self):
        path = os.path.join(tempfile.mkdtemp(), "scorecard.csv")
        with open(path, "w") as f:
            f.write(",".join(score_batch.COLS) + "\n")
        old, new = {"batch": "b1", "role": "check"}, {"batch": "b2", "role": "check"}
        for batch, row in (("b1", old), ("b2", new), ("b2", new)):
            score_batch.save(path, batch, [row])
        with open(path) as f:
            self.assertEqual([l.split(",")[1] for l in f.read().splitlines()], ["batch", "b1", "b2"])

    def test_fetch_before_robots_is_a_rule_break(self):
        run = tempfile.mkdtemp()
        os.makedirs(os.path.join(run, "c"))
        with open(os.path.join(run, "c", "searches.jsonl"), "w") as f:
            f.write(json.dumps({"tool": "fetch", "url": "https://b.gov/x"}) + "\n")
            f.write(json.dumps({"tool": "robots.txt", "url": "https://a.gov/robots.txt"}) + "\n")
            f.write(json.dumps({"tool": "fetch", "url": "https://a.gov/y"}) + "\n")
            f.write(json.dumps({"tool": "web search", "query": "q"}) + "\n")
        row = score_batch.discovery_row(run, "c")
        self.assertEqual(row["rule_breaks"], 1)
        self.assertEqual((row["searches"], row["fetches"]), (1, 2))
        shutil.rmtree(run)

    def test_amount_must_be_in_passage(self):
        self.assertTrue(score_batch.amount_in(41000, "not to exceed $41,000 toward"))
        self.assertFalse(score_batch.amount_in(41000, "not to exceed $14,000"))
        self.assertTrue(score_batch.amount_in(125000, "Annual request of $125k"))
        self.assertFalse(score_batch.amount_in(25000, "Annual request of $125k"))


if __name__ == "__main__":
    unittest.main()


class TestConnecticutBidCheck(unittest.TestCase):
    def record(self, title, description=""):
        return {"bidid": 7, "bidNumber": "R-1", "title": title, "description": description, "startDate": 1704931200000,
                "openDate": 1706745600000, "creatorOrg": {"name": "Stamford, City of", "login": "secret"}, "creator": {"email": "a@b.gov"}}

    def test_imagery_bid_kept_and_library_dropped(self):
        self.assertTrue(check_ctsource.is_imagery(check_ctsource.slim(self.record("GIS Orthophotography"))))
        self.assertFalse(check_ctsource.is_imagery(check_ctsource.slim(self.record("Library roof repair"))))

    def test_contact_details_are_left_out(self):
        bid = check_ctsource.slim(self.record("Aerial imagery", "Call 203-555-0100 or (203) 555-0101, or write x.y@town.gov today"))
        self.assertEqual(bid["description"], "Call [phone] or [phone], or write [email] today")
        self.assertNotIn("secret", str(bid))
        self.assertEqual((bid["issued"], bid["due"]), ("2024-01-11", "2024-02-01"))


class TestCommbuys(unittest.TestCase):
    ROW = ('<tr data-ri="0"><td><a href="/x">BD-27-1-A-1</a></td><td>BD-27-1-A-1</td><td>Town of A</td><td></td><td></td>'
           '<td>Staff Name</td><td>{}</td><td>01/27/2027 2:00 PM</td><td></td><td>Sent</td><td></td></tr>')

    def test_row_is_read_without_the_buyers_name(self):
        import check_commbuys
        bid = check_commbuys.parse(self.ROW.format("GIS &amp; Aerial Mapping"))[0]
        self.assertEqual((bid["bid_id"], bid["agency"], bid["title"], bid["opens"]), ("BD-27-1-A-1", "Town of A", "GIS & Aerial Mapping", "2027-01-27"))
        self.assertNotIn("Staff Name", str(bid))
        self.assertTrue(check_commbuys.is_imagery(bid))

    def test_njstart_opening_date_is_not_the_posting_date(self):
        import check_commbuys
        row = ('<tr data-ri="0"><td>26X</td><td>26X</td><td>Division A</td><td></td><td></td><td>Staff Name</td><td>Aerial photos</td>'
               '<td>06/25/2026 5:00 AM</td><td>01/05/2027 2:00 PM</td><td></td><td>Sent</td></tr>')
        bid = check_commbuys.parse(row, check_commbuys.SITES["njstart"][1])[0]
        self.assertEqual(bid["opens"], "2027-01-05")
        self.assertTrue(bid["url"].startswith("https://www.njstart.gov/"))

    def test_medical_and_police_words_are_not_imagery(self):
        import check_commbuys
        flag = lambda t: check_commbuys.is_imagery({"title": t})
        self.assertFalse(flag("MRC Prosthetic and Orthopedic devices"))
        self.assertFalse(flag("SP27-RADARLIDAR-X66 Radar and Lidar Equip and Calibration"))
        self.assertTrue(flag("Orthophotography and planimetric mapping"))
        self.assertTrue(flag("Statewide LiDAR"))


class TestExcerptHeaders(unittest.TestCase):
    def test_nearest_real_meeting_header_is_kept(self):
        import excerpt
        lines = ["The February 10, 2025, Regular Meeting of the County Legislature was called to order at 6:30"]
        lines += ["RE: APPROVE THE MINUTES OF THE", "JANUARY 13, 2025 REGULAR MEETING OF THE COUNTY LEGISLATURE"]
        lines += ["filler"] * 60 + ["WHEREAS, the cost of this orthoimagery upgrade is $49,400.00"]
        text, _, _ = excerpt.excerpt("\n".join(lines), window=2)
        self.assertIn("February 10, 2025, Regular Meeting", text)
        self.assertNotIn("JANUARY 13, 2025", text)


class TestWhereWeAre(unittest.TestCase):
    """The keep-searching skill resumes a batch at the first step this list names."""

    def setUp(self):
        self.root, self.name = tempfile.mkdtemp(), "2026-01-01-batch9"
        self.run = os.path.join(self.root, "eval", "runs", self.name)
        for d in (os.path.join(self.run, "a"), os.path.join(self.root, "eval", "results"), os.path.join(self.root, "docs")):
            os.makedirs(d)
        self.write("eval/scorecard.csv", "date,batch\n")
        self.write("docs/run-log.md", "batch 90\n")

    def tearDown(self):
        shutil.rmtree(self.root)

    def write(self, path, text):
        with open(os.path.join(self.root, path), "w") as f:
            f.write(text)

    def test_steps_leave_the_list_as_their_files_appear(self):
        run = f"eval/runs/{self.name}/"
        self.assertEqual(len(where_we_are.missing_steps(self.root, self.name)), 7)
        self.write(run + "a/sources.jsonl", "")
        self.write(run + "docs.csv", "")
        self.write(run + "extracted.json", "[]")
        self.assertTrue(where_we_are.missing_steps(self.root, self.name)[0].startswith("check"))
        self.write(run + "checked.json", '[{"verdict": "read by the main session; no second reader in this batch"}]')
        self.assertTrue(where_we_are.missing_steps(self.root, self.name)[0].startswith("check"))
        self.write(run + "checked.json", '[{"verdict": "supported"}]')
        self.write("eval/scorecard.csv", f"date,batch\n2026-01-01,{self.name}\n")
        self.write(f"eval/results/{self.name}.md", "")
        self.write("docs/run-log.md", "Checked batch 9.\n")
        self.assertEqual(where_we_are.missing_steps(self.root, self.name), [])
