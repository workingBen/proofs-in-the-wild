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
import review_catches as rev  # noqa: E402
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

    def test_inline_tags_join_text_and_block_tags_separate_it(self):
        self.assertEqual(cat.page_text("<p>foo<b>bar</b>baz</p>"), "foobarbaz")
        self.assertEqual(cat.page_text("<p>one</p><p>two</p>"), "one two")
        self.assertEqual(cat.page_text("a<br>b<li>c</li><td>d</td>"), "a b c d")

    def test_import_skips_a_score_entry_without_where_or_quote(self):
        self.score["flaws"][0]["skills"]["design-review"].pop("where")
        self.score["flaws"][1]["skills"]["design-review"] = {"status": "on_page", "where": "design-review.html"}
        write(os.path.join(self.root, STACK, "runs", RUN, "score.json"), json.dumps(self.score))
        import io
        import contextlib
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            drafts = cat.import_scored(self.root)
        self.assertEqual(drafts, [])
        self.assertIn(RUN, err.getvalue())
        self.assertIn("where", err.getvalue())
        self.assertIn("quote", err.getvalue())

    def test_pr_qa_quote_can_come_from_the_pages_embedded_data(self):
        data = {"prs": [{"narrative": "Hero becomes two columns.", "findings": [
            {"severity": "warning", "title": "Card titles break mid-word",
             "detail": "At desktop widths 'authenticat / ion' appears."}]}]}
        write(os.path.join(self.root, STACK, "runs", RUN, "pages", "pr-qa.html"),
              "<html><body><main id=app></main><script>const DATA = %s;\n(function(){})();</script></body></html>"
              % json.dumps(data))
        c = self.catch(skill="pr-qa", kind="found-in-app", quote="Card titles break mid-word At desktop widths",
                       page="%s/runs/%s/pages/pr-qa.html" % (STACK, RUN))
        c.pop("flaw_id")
        self.assertEqual(cat.validate([c], self.root), [])
        c["quote"] = "Card titles never break"
        self.assertTrue(cat.validate([c], self.root))
        c["quote"] = "Hero becomes two columns."
        problems = cat.validate([c], self.root)
        self.assertTrue(any("quote not on page" in p for p in problems), problems)

    def test_page_name_may_carry_a_suffix_after_the_skill(self):
        write(os.path.join(self.root, STACK, "runs", RUN, "pages", "design-review-final.html"), DR_HTML)
        c = self.catch(kind="found-in-app", page="%s/runs/%s/pages/design-review-final.html" % (STACK, RUN))
        c.pop("flaw_id")
        self.assertEqual(cat.validate([c], self.root), [])


class ReviewSpec(unittest.TestCase):
    def test_review_spec_has_one_item_per_catch_grouped_by_skill(self):
        def mk(i, skill):
            return {"id": "c%d" % i, "skill": skill, "stack": "astro", "run_id": "astro-run1-x",
                    "proofs": "1.6.5", "kind": ["planted", "found-after", "found-in-app"][i % 3],
                    "problem": "Problem %d is plain." % i, "quote": "The exact <quote> %d" % i,
                    "page": "astro/runs/astro-run1-x/pages/%s.html" % skill, "group": "g%d" % i,
                    "approved": None}
        catches = [mk(0, "design-review"), mk(1, "design-review"), mk(2, "pr-qa")]
        spec = rev.build_spec(catches)
        self.assertEqual(len(spec["sections"]), 2)
        items = [it for s in spec["sections"] for it in s["items"]]
        self.assertEqual(len(items), 3)
        for it, c in zip(items, catches):
            self.assertIn("The exact &lt;quote&gt; %d" % int(c["id"][1:]), it["body_html"])
            self.assertIn("github.com/workingBen/proofs-in-the-wild/blob/main/" + c["page"], it["body_html"])
            self.assertIn("1.6.5", it["body_html"])
        c2 = dict(catches[0], note="My recommendation: deny, because x.")
        self.assertIn("My recommendation: deny, because x.", rev.item_html(c2))
        self.assertIn("Planted", items[0]["body_html"])
        self.assertIn("Found after", items[1]["body_html"])
        self.assertEqual(spec["project"]["session"], "GL - Proofs in the Wild 2")
        self.assertEqual({b["state"] for b in spec["decisions"]["buttons"]}, {"accept", "deny", "revise"})


class ReviewImages(unittest.TestCase):
    def test_item_with_images_shows_card_and_before_after(self):
        c = {"id": "c1", "skill": "pr-qa", "stack": "astro", "run_id": "astro-run1-x",
             "proofs": "1.6.5", "kind": "planted", "problem": "P.", "quote": "Q",
             "page": "astro/runs/astro-run1-x/pages/pr-qa.html", "group": "g"}
        names = rev.shot_names(c)
        body = rev.item_html(c, {"card": names["card"], "before": names["before"],
                                 "after": names["after"]})
        for text in ("What Proofs showed", "The app", "Before", "After"):
            self.assertIn(text, body)
        for name in (names["card"], names["before"], names["after"]):
            self.assertIn("{{asset:%s}}" % name, body)
        self.assertLess(body.index("What Proofs showed"), body.index("The app"))
        self.assertLess(body.index("The app"), body.index("<blockquote>"))

    def test_build_spec_maps_existing_shots_to_assets(self):
        d = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, d)
        c = {"id": "c1", "skill": "pr-qa", "stack": "astro", "run_id": "r1", "proofs": "1",
             "kind": "planted", "problem": "P.", "quote": "Q", "page": "a/pr-qa.html",
             "group": "g", "viewports": [390]}
        for f in ("c1-card.jpg", "r1-390-before.jpg", "r1-390-after.jpg"):
            write(os.path.join(d, f), "x")
        spec = rev.build_spec([c], shots_dir=d, spec_dir=d)
        self.assertEqual(set(spec["assets"]), {"c1-card.jpg", "r1-390-before.jpg", "r1-390-after.jpg"})
        self.assertNotIn("assets", rev.build_spec([c]))


class Privacy(unittest.TestCase):
    def test_scan_finds_audit_patterns(self):
        for text in ("/Users/x", "see /home/a", "claude.ai/code/session_abc", "file:///x"):
            self.assertTrue(privacy.scan_text(text), text)
        self.assertEqual(privacy.scan_text("nothing private here"), [])


def tiny_png(path, w, h):
    import struct
    import zlib
    os.makedirs(os.path.dirname(path), exist_ok=True)
    raw = b"".join(b"\x00" + b"".join(bytes([x % 256, y % 256, 120]) for x in range(w)) for y in range(h))

    def chunk(t, d):
        c = struct.pack(">I", len(d)) + t + d
        return c + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


class Crops(unittest.TestCase):
    def test_crops_writes_both_images_and_fails_on_a_catch_without_any(self):
        import subprocess
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        for name in ("app-before-390.png", "app-after-390.png"):
            tiny_png(os.path.join(root, "demo", "runs", "r1", "screens", name), 390, 900)
        base = {"skill": "design-review", "stack": "demo", "approved": True}
        good = dict(base, id="good", run_id="r1", box={"vp": 390, "x": 10, "y": 100, "w": 300, "h": 200})
        bad = dict(base, id="bad", run_id="r1")
        os.makedirs(os.path.join(root, "site-src"))
        cj = os.path.join(root, "site-src", "catches.json")
        with open(cj, "w") as f:
            json.dump([good, bad], f)
        out = os.path.join(root, "out")
        r = subprocess.run(["node", os.path.join(HERE, "..", "site-src", "crops.cjs"), cj, out],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("bad", r.stdout + r.stderr)
        for n in ("good-before.jpg", "good-after.jpg"):
            self.assertTrue(os.path.getsize(os.path.join(out, n)) > 0, n)
        self.assertFalse(os.path.exists(os.path.join(out, "bad-before.jpg")))


if __name__ == "__main__":
    unittest.main()
