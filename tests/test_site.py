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
import build  # noqa: E402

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
            self.assertIn("github.com/workingBen/proofs-in-the-wild/blob/main/" + c["page"], it["body_html"])  # review page keeps blob links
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


class Generator(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)
        for stack, run in (("alpha", "alpha-run1"), ("alpha", "alpha-run2"), ("beta", "beta-run1")):
            write(os.path.join(self.root, stack, "runs", run, "result.json"), json.dumps(
                {"run_id": run, "proofs": "1.6.7", "pr": "https://github.com/o/r/pull/1",
                 "results": {"design-review": "pass", "commit-pr-pr-qa": "pass (2 approvals)"}}))
        write(os.path.join(self.root, "alpha", "runs", "alpha-run1", "score.json"),
              json.dumps({"detection": {"pass": True}}))
        self.catches = [
            self.mk("c1", "design-review", "alpha", "alpha-run1", "flaw-one", True),
            self.mk("c2", "design-review", "alpha", "alpha-run2", "flaw-one", True),
            self.mk("c3", "pr-qa", "alpha", "alpha-run1", "flaw-one", True),
            self.mk("c4", "design-review", "beta", "beta-run1", "flaw-two", True),
            self.mk("c5", "pr-qa", "beta", "beta-run1", "hidden-none", None, quote="SECRET-NONE"),
            self.mk("c6", "pr-qa", "beta", "beta-run1", "hidden-false", False, quote="SECRET-FALSE"),
        ]
        self.save()

    def mk(self, cid, skill, stack, run, group, approved, quote=None):
        return {"id": cid, "skill": skill, "stack": stack, "run_id": run, "proofs": "1.6.7",
                "kind": "planted", "problem": "Problem %s." % cid, "quote": quote or "Quote %s" % cid,
                "page": "%s/runs/%s/pages/%s.html" % (stack, run, skill), "group": group,
                "approved": approved}

    def save(self):
        write(os.path.join(self.root, "site-src", "catches.json"), json.dumps(self.catches))
        for c in self.catches:
            if c["approved"] is True:
                for suffix in ("before", "after"):
                    write(os.path.join(self.root, "docs", "assets", "catches",
                                       "%s-%s.jpg" % (c["id"], suffix)), "x")

    def pages(self):
        out = {}
        docs = os.path.join(self.root, "docs")
        for base, dirs, files in os.walk(docs):
            if "superpowers" in dirs:
                dirs.remove("superpowers")
            for f in files:
                if f.endswith((".html", ".css")):
                    path = os.path.join(base, f)
                    with open(path, encoding="utf-8") as fh:
                        out[os.path.relpath(path, docs)] = fh.read()
        return out

    def test_one_flaw_in_two_runs_and_two_skills_counts_once(self):
        c = cat.counts([x for x in self.catches if x["group"] == "flaw-one"], self.root)
        self.assertEqual(c["problems"], 1)
        self.assertEqual(c["runs"], 3)
        self.assertEqual(c["stacks"], 2)

    def test_unapproved_catches_are_not_counted_or_shown(self):
        self.assertEqual(cat.counts(self.catches, self.root)["problems"], 2)
        self.assertEqual(build.main(["build.py", "--root", self.root]), 0)
        pages = self.pages()
        self.assertTrue(pages)
        for name, text in pages.items():
            for hidden in ("SECRET-NONE", "SECRET-FALSE", "c5-", "c6-"):
                self.assertNotIn(hidden, text, name)

    def test_every_number_links_to_how_we_test(self):
        import re
        self.assertEqual(build.main(["build.py", "--root", self.root]), 0)
        index = self.pages()["index.html"]
        for anchor in ("stacks", "problems", "runs"):
            self.assertTrue(re.search(r'href="how-we-test\.html#%s">\s*<strong>\d+</strong>' % anchor,
                                      index), anchor)
            self.assertIn('id="%s"' % anchor, self.pages()["how-we-test.html"])

    def test_build_refuses_a_private_path(self):
        import subprocess
        self.catches[0]["quote"] = "Look in /Users/x/app for it"
        self.save()
        r = subprocess.run([sys.executable, os.path.join(HERE, "..", "site-src", "build.py"),
                            "--root", self.root], capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("design-review.html", r.stdout + r.stderr)
        self.assertIn("/Users/", r.stdout + r.stderr)

    def test_build_leaves_docs_superpowers_alone(self):
        sentinel = os.path.join(self.root, "docs", "superpowers", "plan.md")
        write(sentinel, "keep me")
        self.assertEqual(build.main(["build.py", "--root", self.root]), 0)
        with open(sentinel, encoding="utf-8") as f:
            self.assertEqual(f.read(), "keep me")
        self.assertEqual(os.listdir(os.path.dirname(sentinel)), ["plan.md"])

    def test_no_link_to_transcripts_or_ev(self):
        import re
        self.assertEqual(build.main(["build.py", "--root", self.root]), 0)
        for name, text in self.pages().items():
            for href in re.findall(r'href="([^"]*)"', text):
                self.assertNotIn("/transcripts/", href, name)
                self.assertNotIn("/ev/", href, name)

    def test_type_floor(self):
        import re
        self.assertEqual(build.main(["build.py", "--root", self.root]), 0)
        css = self.pages()["site.css"]

        def px(v, unit):
            return float(v) * (16 if unit == "rem" else 1)
        sizes = [px(v, u) for v, u in re.findall(r"font-size:\s*([\d.]+)(px|rem)", css)]
        # the `font:` shorthand: [style] weight size[/line-height] family
        sizes += [px(v, u) for v, u in re.findall(
            r"(?<![-\w])font:\s*(?:[a-z]+\s+)?(?:\d{3}\s+)?([\d.]+)(px|rem)\b", css)]
        self.assertTrue(sizes)
        self.assertGreaterEqual(min(sizes), 16)
        body = re.search(r"body\s*{[^}]*font-size:\s*([\d.]+)(px|rem)", css)
        self.assertTrue(body)
        self.assertGreaterEqual(px(*body.groups()), 18)


REPO_ROOT = os.path.abspath(os.path.join(HERE, ".."))
COUNTS_RE = r"<!-- counts:start -->(.*?)<!-- counts:end -->"


def readme_numbers(text):
    """The three numbers between the README's counts markers, in order: stacks, problems, runs."""
    import re
    m = re.search(COUNTS_RE, text, re.S)
    if not m:
        return None
    nums = [int(n) for n in re.findall(r"\*\*(\d+)\*\*", m.group(1))]
    return dict(zip(("stacks", "problems", "runs"), nums))


class Readme(unittest.TestCase):
    def read(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    def test_readme_counts_match_the_data(self):
        # A build rewrites stale numbers between the markers from counts().
        root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, root)
        write(os.path.join(root, "alpha", "runs", "alpha-run1", "result.json"), json.dumps(
            {"run_id": "alpha-run1", "proofs": "1.6.7", "results": {"design-review": "pass"}}))
        catches = [{"id": "c1", "skill": "design-review", "stack": "alpha", "run_id": "alpha-run1",
                    "proofs": "1.6.7", "kind": "planted", "problem": "P.", "quote": "Q",
                    "page": "alpha/runs/alpha-run1/pages/design-review.html", "group": "g1",
                    "approved": True}]
        write(os.path.join(root, "site-src", "catches.json"), json.dumps(catches))
        for suffix in ("before", "after"):
            write(os.path.join(root, "docs", "assets", "catches", "c1-%s.jpg" % suffix), "x")
        write(os.path.join(root, "README.md"),
              "# x\n\n<!-- counts:start -->\n**99** stacks, **99** problems, **99** runs\n"
              "<!-- counts:end -->\n\nTail stays.\n")
        self.assertEqual(build.main(["build.py", "--root", root]), 0)
        text = self.read(os.path.join(root, "README.md"))
        want = cat.counts(catches, root)
        self.assertEqual(readme_numbers(text), want)
        self.assertIn("Tail stays.", text)
        # And the committed README is in step with the committed data.
        real = self.read(os.path.join(REPO_ROOT, "README.md"))
        real_want = cat.counts(cat.load(os.path.join(REPO_ROOT, "site-src", "catches.json")), REPO_ROOT)
        self.assertEqual(readme_numbers(real), real_want)

    def test_readme_has_no_12_skills(self):
        import re
        text = self.read(os.path.join(REPO_ROOT, "README.md"))
        self.assertIsNone(re.search(r"\b12\s+skills|skills-12\b", text))
        self.assertIn("13 skills", text)

    def test_every_video_in_docs_is_under_2mb(self):
        """Videos get their own cap; images keep the 400 KB one."""
        found = 0
        for base, dirs, files in os.walk(os.path.join(REPO_ROOT, "docs")):
            for f in files:
                if f.endswith((".mp4", ".webm", ".mov")):
                    found += 1
                    path = os.path.join(base, f)
                    self.assertLess(os.path.getsize(path), 2 * 1024 * 1024, os.path.relpath(path, REPO_ROOT))
        self.assertGreater(found, 0)

    def test_every_video_plays_like_a_gif_and_has_a_poster(self):
        import re
        text = self.read(os.path.join(REPO_ROOT, "docs", "index.html"))
        videos = re.findall(r"<video\b[^>]*>", text)
        self.assertEqual(len(videos), 2)
        for v in videos:
            for attr in ("autoplay", "muted", "loop", "playsinline"):
                self.assertRegex(v, r"\s%s[\s>=]" % attr, v)
            poster = re.search(r'\sposter="([^"]+)"', v)
            self.assertTrue(poster, v)
            for name in [poster.group(1)] + re.findall(r'data-dark-(?:src|poster)="([^"]+)"', v):
                path = os.path.join(REPO_ROOT, "docs", name)
                self.assertTrue(os.path.isfile(path), name)
                if name.endswith(".jpg"):
                    self.assertLess(os.path.getsize(path), 150 * 1024, name)

    def test_every_found_box_sits_inside_its_image(self):
        catches = cat.load(os.path.join(REPO_ROOT, "site-src", "catches.json"))
        boxes = 0
        for c in catches:
            for key, crop in (("found", c.get("box_after") or c.get("box")), ("found_before", c.get("box"))):
                f = c.get(key)
                if not f:
                    continue
                boxes += 1
                self.assertTrue(crop, "%s %s has no crop" % (c["id"], key))
                self.assertTrue(f["w"] > 0 and f["h"] > 0, "%s %s" % (c["id"], key))
                self.assertTrue(crop["x"] <= f["x"] and f["x"] + f["w"] <= crop["x"] + crop["w"]
                                and crop["y"] <= f["y"] and f["y"] + f["h"] <= crop["y"] + crop["h"],
                                "%s %s %s is outside %s" % (c["id"], key, f, crop))
                if key == "found" and c.get("found_line"):
                    ln = c["found_line"]
                    self.assertTrue(crop["x"] <= ln["x"] <= crop["x"] + crop["w"]
                                    and crop["y"] <= ln["y"] <= crop["y"] + crop["h"], c["id"])
        self.assertGreaterEqual(boxes, 8)

    def test_every_image_in_docs_exists_and_is_under_400kb(self):
        import re
        docs = os.path.join(REPO_ROOT, "docs")
        refs = []
        for base, dirs, files in os.walk(docs):
            if "superpowers" in dirs:
                dirs.remove("superpowers")
            for f in files:
                path = os.path.join(base, f)
                if f.endswith((".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg")):
                    self.assertLess(os.path.getsize(path), 400 * 1024, os.path.relpath(path, REPO_ROOT))
                if f.endswith(".html"):
                    for src in re.findall(r'<img[^>]*\ssrc="([^"]+)"', self.read(path)):
                        # The other-work GIFs are the no-video fallback, served by their own sites.
                        if not src.startswith("https://"):
                            refs.append((path, src))
        readme = os.path.join(REPO_ROOT, "README.md")
        for src in re.findall(r'(?:src|srcset)="([^"]+)"', self.read(readme)):
            if not src.startswith("http"):
                refs.append((readme, src))
        self.assertTrue(refs)
        for page, src in refs:
            full = os.path.normpath(os.path.join(os.path.dirname(page), src))
            self.assertTrue(os.path.isfile(full), "%s -> %s" % (os.path.relpath(page, REPO_ROOT), src))

    def test_every_local_link_resolves(self):
        """Every href and src in docs/ and the README: local files exist, #anchors exist on the
        target page, and GitHub blob links point at files committed in this repo."""
        import re
        import subprocess
        import urllib.parse
        blob_prefix = "https://github.com/workingBen/proofs-in-the-wild/blob/main/"
        site_prefix = "https://workingben.github.io/proofs-in-the-wild/"
        pages = [os.path.join(REPO_ROOT, "README.md")]
        for dirpath, dirs, files in os.walk(os.path.join(REPO_ROOT, "docs")):
            dirs[:] = [d for d in dirs if d != "superpowers"]
            pages += [os.path.join(dirpath, f) for f in files if f.endswith(".html")]
        committed = set(subprocess.run(["git", "ls-files"], cwd=REPO_ROOT, capture_output=True,
                                       text=True, check=True).stdout.splitlines())
        checked = 0
        for page in pages:
            text = self.read(page)
            where = os.path.relpath(page, REPO_ROOT)
            for url in re.findall(r'(?:href|src|srcset)="([^"]+)"', text):
                if url.startswith(blob_prefix):
                    rel = urllib.parse.unquote(url[len(blob_prefix):].split("#")[0])
                    self.assertIn(rel, committed, "%s -> %s" % (where, url))
                    checked += 1
                    continue
                if re.match(r"(\.\./)*view/", url):
                    rel = urllib.parse.unquote(re.sub(r"^(\.\./)*view/", "", url).split("#")[0])
                    self.assertTrue(os.path.isfile(os.path.join(REPO_ROOT, rel)), "%s -> %s" % (where, url))
                    checked += 1
                    continue
                if url.startswith(site_prefix):
                    url = url[len(site_prefix):] or "index.html"
                    base = os.path.join(REPO_ROOT, "docs")
                elif re.match(r"[a-z][a-z0-9+.-]*:", url) or url.startswith("//"):
                    continue
                else:
                    base = os.path.dirname(page)
                path, _, frag = url.partition("#")
                path = urllib.parse.unquote(path.split("?")[0])
                target = page if not path else os.path.normpath(os.path.join(base, path))
                self.assertTrue(os.path.isfile(target), "%s -> %s" % (where, url))
                checked += 1
                # #stack-<name> is the skill pages' filter: site.js reads it, no element has that id.
                if frag and not frag.startswith("stack-") and target.endswith(".html"):
                    self.assertRegex(self.read(target), r'id="%s"' % re.escape(frag),
                                     "%s -> %s (no such anchor)" % (where, url))
        self.assertGreater(checked, 50)


class PagesPublishTest(unittest.TestCase):
    ROOT = os.path.normpath(os.path.join(HERE, ".."))

    def view_links(self):
        import re
        import urllib.parse
        found = set()
        docs = os.path.join(self.ROOT, "docs")
        for d, dirs, names in os.walk(docs):
            dirs[:] = [x for x in dirs if x != "superpowers"]
            for n in names:
                if n.endswith(".html"):
                    with open(os.path.join(d, n), encoding="utf-8") as f:
                        for m in re.findall(r'href="(?:\.\./)*view/([^"#]+)"', f.read()):
                            found.add(urllib.parse.unquote(m))
        return found

    def test_every_view_link_maps_to_a_repo_file(self):
        links = self.view_links()
        self.assertGreater(len(links), 20)
        for rel in links:
            self.assertTrue(os.path.isfile(os.path.join(self.ROOT, rel)), rel)

    def test_assemble_pages_builds_the_site(self):
        sys.path.insert(0, os.path.join(HERE, "..", "site-src"))
        import assemble_pages
        out = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, out, True)
        site = os.path.join(out, "_site")
        self.assertEqual(assemble_pages.main(["assemble_pages.py", "--root", self.ROOT, "--out", site]), 0)
        self.assertTrue(os.path.isfile(os.path.join(site, "index.html")))
        self.assertTrue(os.path.isfile(os.path.join(site, ".nojekyll")))
        skills = os.listdir(os.path.join(self.ROOT, "docs", "skills"))
        self.assertTrue(skills)
        for n in skills:
            self.assertTrue(os.path.isfile(os.path.join(site, "skills", n)), n)
        for rel in self.view_links():
            self.assertTrue(os.path.isfile(os.path.join(site, "view", rel)), rel)
        self.assertFalse(os.path.exists(os.path.join(site, "superpowers")))
        self.assertFalse(os.path.exists(os.path.join(site, "docs")))

    def test_workflow_skips_private_repos(self):
        with open(os.path.join(self.ROOT, ".github", "workflows", "pages.yml"), encoding="utf-8") as f:
            self.assertIn("if: ${{ !github.event.repository.private }}", f.read())


class NoPullLinksTest(unittest.TestCase):
    """The public repo has no pull request pages, so nothing may link to one."""

    def test_no_pull_links_in_docs_or_readme(self):
        root = os.path.join(HERE, "..")
        files = [os.path.join(root, "README.md")]
        for d, dirs, names in os.walk(os.path.join(root, "docs")):
            if os.path.relpath(d, os.path.join(root, "docs")).split(os.sep)[0] == "superpowers":
                continue
            files += [os.path.join(d, n) for n in names if n.endswith((".html", ".md", ".js", ".json"))]
        for f in files:
            with open(f, encoding="utf-8") as fh:
                self.assertNotIn("/pull/", fh.read(), f)


if __name__ == "__main__":
    unittest.main()
