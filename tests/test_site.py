"""Tests for site-src (catches schema, validator, importer). Stdlib only."""
import json
import os
import shutil
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "site-src"))

import catches as cat  # noqa: E402
import privacy  # noqa: E402

RUN = "demo-run1-20261124-1409"
STACK = "demo"

DR_HTML = (
    "<html><body><h1>Design review</h1>"
    "<p>Steps heading is off-center (152 px vs 24 px)</p>"
    "<p>See &ldquo;sections without headings&rdquo; &amp; more.</p>"
    "</body></html>"
)
QA_HTML = "<html><body><p>The off-center steps column at 1440 is fixed</p></body></html>"


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class Catches(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        run = os.path.join(self.root, STACK, "runs", RUN)
        write(os.path.join(run, "result.json"), json.dumps({"run_id": RUN, "proofs": "1.6.7"}))
        write(os.path.join(run, "pages", "design-review.html"), DR_HTML)
        write(os.path.join(run, "pages", "pr-qa.html"), QA_HTML)
        write(os.path.join(self.root, STACK, "flaws.json"), json.dumps({
            "stack": STACK,
            "flaws": [
                {"id": "steps-off-center", "viewports": [1440], "what": "Steps are off center."},
                {"id": "no-heading", "viewports": [1440, 390], "what": "Blocks lack headings."},
            ]}))
        self.score = {"stack": STACK, "run": RUN, "flaws": [
            {"id": "steps-off-center", "viewports": [1440], "skills": {
                "design-review": {"status": "on_page",
                                  "quote": "Steps heading is off-center (152 px vs 24 px)",
                                  "where": "design-review.html"},
                "pr-qa": {"status": "on_page",
                          "quote": "The off-center steps column at 1440 is fixed",
                          "where": "pr-qa.html"}}},
            {"id": "no-heading", "viewports": [1440, 390], "skills": {
                "design-review": {"status": "missed"},
                "pr-qa": {"status": "on_page",
                          "quote": "the sideways scroll is gone", "where": "pr-qa.html"}}},
        ]}
        write(os.path.join(run, "score.json"), json.dumps(self.score))

    def catch(self, **over):
        c = {
            "id": "demo-steps", "skill": "design-review", "stack": STACK, "run_id": RUN,
            "proofs": "1.6.7", "kind": "planted", "problem": "The steps heading sat off center.",
            "quote": "Steps heading is off-center (152 px vs 24 px)",
            "page": "%s/runs/%s/pages/design-review.html" % (STACK, RUN),
            "group": "steps-off-center", "flaw_id": "steps-off-center",
            "viewports": [1440], "approved": None,
        }
        c.update(over)
        return c

    def test_valid_catch_passes(self):
        self.assertEqual(cat.validate([self.catch()], self.root), [])

    def test_quote_not_on_page_fails(self):
        problems = cat.validate([self.catch(quote="Steps heading is centered")], self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("demo-steps", problems[0])
        self.assertIn("quote not on page", problems[0])

    def test_quote_matches_through_entities_and_curly_quotes(self):
        c = self.catch(kind="found-after", flaw_id=None, quote="“sections without headings” & more")
        c.pop("flaw_id")
        self.assertEqual(cat.validate([c], self.root), [])

    def test_planted_needs_its_flaw_and_an_on_page_score(self):
        missing = self.catch(flaw_id="nope")
        self.assertTrue(cat.validate([missing], self.root))
        missed = self.catch(flaw_id="no-heading", group="no-heading")
        problems = cat.validate([missed], self.root)
        self.assertTrue(any("missed" in p or "not on_page" in p for p in problems), problems)

    def test_page_must_be_that_skills_page(self):
        c = self.catch(skill="pr-qa", quote="The off-center steps column at 1440 is fixed")
        problems = cat.validate([c], self.root)
        self.assertTrue(any("not the pr-qa page" in p for p in problems), problems)

    def test_private_path_in_any_field_fails(self):
        c = self.catch(problem="Look in /Users/someone/x for it.")
        problems = cat.validate([c], self.root)
        self.assertTrue(any("problem" in p and "/Users/" in p for p in problems), problems)

    def test_import_skips_pr_qa_verifications(self):
        drafts = cat.import_scored(self.root)
        self.assertEqual([d for d in drafts if d["skill"] == "pr-qa"], [])

    def test_import_keeps_design_review_on_page(self):
        drafts = cat.import_scored(self.root)
        self.assertEqual(len(drafts), 1)
        d = drafts[0]
        self.assertEqual(d["kind"], "planted")
        self.assertEqual(d["skill"], "design-review")
        self.assertEqual(d["group"], "steps-off-center")
        self.assertEqual(d["flaw_id"], "steps-off-center")
        self.assertEqual(d["quote"], "Steps heading is off-center (152 px vs 24 px)")
        self.assertEqual(d["page"], "%s/runs/%s/pages/design-review.html" % (STACK, RUN))
        self.assertEqual(d["proofs"], "1.6.7")
        self.assertIsNone(d["approved"])
        self.assertEqual(cat.validate(drafts, self.root), [])


class Privacy(unittest.TestCase):
    def test_scan_finds_audit_patterns(self):
        for text in ("/Users/x", "see /home/a", "claude.ai/code/session_abc", "file:///x"):
            self.assertTrue(privacy.scan_text(text), text)
        self.assertEqual(privacy.scan_text("nothing private here"), [])


if __name__ == "__main__":
    unittest.main()
