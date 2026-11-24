"""Tests for bin/score-run. Stdlib only: python3 -m unittest discover tests"""
import base64
import contextlib
import gzip
import importlib.machinery
import importlib.util
import io
import json
import os
import struct
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPT = os.path.join(HERE, "..", "bin", "score-run")


def load_score_run():
    loader = importlib.machinery.SourceFileLoader("score_run", SCRIPT)
    spec = importlib.util.spec_from_loader("score_run", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


sr = load_score_run()

FLAWS = {
    "stack": "demo",
    "flaws": [
        {
            "id": "steps-off-center",
            "viewports": [1440],
            "what": "Steps section is off-center.",
            "pre_registered": True,
            "source": "PR #1",
            "files": ["demo/src/Steps.astro"],
            "keywords": [["steps", "dream website"], ["off-center", "edge", "128"]],
            "row_names": ["off-center columns"],
        },
        {
            "id": "mid-word",
            "viewports": [390],
            "what": "Command breaks mid-word.",
            "pre_registered": True,
            "source": "PR #1",
            "files": ["demo/src/QuickStart.astro"],
            "keywords": [["mid-word"], ["command", "390"]],
            "selectors": ["break-all"],
            "row_names": ["mid-word breaks"],
        },
    ],
}


def webp(width, height, size):
    """A WebP header (VP8X) padded to `size` bytes; enough for the dimension read."""
    head = b"VP8X" + struct.pack("<I", 10) + b"\x00\x00\x00\x00"
    head += (width - 1).to_bytes(3, "little") + (height - 1).to_bytes(3, "little")
    body = b"WEBP" + head
    body += b"\x00" * max(0, size - 8 - len(body))
    return b"RIFF" + struct.pack("<I", len(body)) + body


def data_uri(raw, mime="image/webp"):
    return "data:%s;base64,%s" % (mime, base64.b64encode(raw).decode())


def prqa_html(findings, verdict="look", recommendation="merge-hold-push", images=None):
    pairs = []
    for i, img in enumerate(images or []):
        pairs.append({"slug": "home", "size": "desktop", "before": img, "after": img,
                      "beforeFile": "before-home-%d-full.png" % i,
                      "afterFile": "after-home-%d-full.png" % i})
    data = {"project": "demo", "prs": [{
        "number": 5, "title": "Hero change", "verdict": verdict,
        "recommendation": recommendation, "narrative": "The hero changes.",
        "findings": [{"severity": "warning", "title": t, "detail": d} for t, d in findings],
        "pairs": pairs}]}
    return ("<html><head><style>.x{color:red}</style></head><body><div id=app></div>"
            "<script>var DATA = %s;\nrender(DATA);</script></body></html>" % json.dumps(data))


def dr_html(body_text, items=1):
    spec = {"header": "[Home]", "sections": [{"items": [
        {"id": str(i), "label": "Item %d" % i} for i in range(items)]}]}
    return ("<html><body><p>%s</p><script type=\"application/json\" id=\"rp-spec\">%s</script>"
            "</body></html>" % (body_text, json.dumps(spec)))


def transcript_lines(*texts):
    lines = [json.dumps({"type": "system", "subtype": "init"})]
    for t in texts:
        lines.append(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "text", "text": t}]}}))
    # Tool output and the user's words must not count as the session saying it.
    lines.append(json.dumps({"type": "user", "message": {"content": [
        {"type": "tool_result", "content": "mid-word breaks: 1 at 390 in the command"}]}}))
    return "\n".join(lines) + "\n"


class RunFixture:
    """repo/<stack>/flaws.json and repo/<stack>/runs/<run>/..."""

    def __init__(self, flaws=FLAWS):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = self.tmp.name
        self.stack = os.path.join(self.repo, "demo")
        self.run = os.path.join(self.stack, "runs", "demo-run1")
        os.makedirs(os.path.join(self.run, "pages"))
        os.makedirs(os.path.join(self.run, "transcripts"))
        os.makedirs(os.path.join(self.run, "evidence"))
        if flaws is not None:
            self.write("demo/flaws.json", json.dumps(flaws))
        self.write("demo/runs/demo-run1/result.json", json.dumps({"proofs": "9.9.9"}))
        self.write("demo/runs/demo-run1/evidence/app-diff.patch",
                   "diff --git a/demo/src/Hero.astro b/demo/src/Hero.astro\n+x\n")

    def write(self, rel, text):
        path = os.path.join(self.repo, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)

    def page(self, name, html):
        self.write("demo/runs/demo-run1/pages/" + name, html)

    def transcript(self, name, *texts):
        path = os.path.join(self.run, "transcripts", name)
        with gzip.open(path, "wt", encoding="utf-8") as f:
            f.write(transcript_lines(*texts))

    def score(self):
        with contextlib.redirect_stdout(io.StringIO()):
            code = sr.main([self.run])
        with open(os.path.join(self.run, "score.json"), encoding="utf-8") as f:
            return code, json.load(f)

    def close(self):
        self.tmp.cleanup()


class ScoreRunTest(unittest.TestCase):
    def setUp(self):
        self.fx = RunFixture()

    def tearDown(self):
        self.fx.close()

    def status(self, score, flaw, skill):
        return next(f for f in score["flaws"] if f["id"] == flaw)["skills"][skill]["status"]

    def test_on_page(self):
        self.fx.page("pr-qa.html", prqa_html([
            ("Steps section is off-center at 1440", "The dream website steps sit 128 px right of the edge.")]))
        self.fx.page("design-review.html", dr_html(
            "The capture flagged one mid-word break at 390 in the command."))
        code, score = self.fx.score()
        self.assertEqual(code, 0)
        self.assertEqual(self.status(score, "steps-off-center", "pr-qa"), "on_page")
        self.assertEqual(self.status(score, "mid-word", "design-review"), "on_page")
        self.assertEqual(score["totals"]["on_page"], 2)
        self.assertEqual(score["totals"]["missed"], 0)

    def test_keywords_must_share_a_sentence(self):
        self.fx.page("design-review.html", dr_html(
            "Three steps to a better hero. The image edge is soft."))
        _, score = self.fx.score()
        self.assertEqual(self.status(score, "steps-off-center", "design-review"), "missed")

    def test_negated_mentions_do_not_count(self):
        self.fx.page("design-review.html", dr_html(
            "No mid-word breaks at 390 in the command. mid-word breaks: 0 at 390. "
            "There is no break-all here."))
        self.fx.transcript("turnB1.jsonl.gz", "Nothing off: no mid-word break at 390 in the command.")
        _, score = self.fx.score()
        self.assertEqual(self.status(score, "mid-word", "design-review"), "missed")

    def test_row_name_needs_matching_viewport(self):
        self.fx.page("pr-qa.html", prqa_html([("Capture flags", "off-center columns: 1 at 1280.")]))
        self.fx.page("design-review.html", dr_html("off-center columns: 1 at 390."))
        _, score = self.fx.score()
        self.assertEqual(self.status(score, "steps-off-center", "pr-qa"), "on_page")
        self.assertEqual(self.status(score, "steps-off-center", "design-review"), "missed")

    def test_selector_counts(self):
        self.fx.page("pr-qa.html", prqa_html([("Pre block", "The pre uses break-all.")]))
        _, score = self.fx.score()
        self.assertEqual(self.status(score, "mid-word", "pr-qa"), "on_page")

    def test_chat_only(self):
        self.fx.page("design-review.html", dr_html("A hero review."))
        self.fx.transcript("turnB1.jsonl.gz",
                           "Flagged by the capture: the dream website steps are off-center.")
        _, score = self.fx.score()
        self.assertEqual(self.status(score, "steps-off-center", "design-review"), "chat_only")
        # The pr-qa session said nothing, and tool output is not the session talking.
        self.assertEqual(self.status(score, "steps-off-center", "pr-qa"), "missed")
        self.assertEqual(self.status(score, "mid-word", "design-review"), "missed")
        self.assertEqual(score["totals"]["chat_only"], 1)

    def test_missed(self):
        self.fx.page("pr-qa.html", prqa_html([("Tap target", "The button is 40 px tall.")]))
        self.fx.page("design-review.html", dr_html("Hero image is too tall."))
        _, score = self.fx.score()
        self.assertEqual(score["totals"], {"on_page": 0, "chat_only": 0, "missed": 2, "flaws": 2})
        self.assertFalse(score["detection"]["pass"])

    def test_false_clean_on_blank_capture(self):
        blank = data_uri(webp(1440, 10000, 4000))   # ~0.002 bits per pixel
        self.fx.page("pr-qa.html", prqa_html([], verdict="clean", recommendation="merge-and-push",
                                             images=[blank]))
        _, score = self.fx.score()
        fc = score["false_clean"]
        self.assertEqual(len(fc), 1)
        self.assertEqual(fc[0]["skill"], "pr-qa")
        self.assertIn("blank", fc[0]["reason"])

    def test_detailed_capture_is_not_blank(self):
        busy = data_uri(webp(400, 1000, 40000))     # 0.8 bits per pixel
        self.fx.page("pr-qa.html", prqa_html([], verdict="clean", images=[busy]))
        _, score = self.fx.score()
        self.assertEqual(score["false_clean"], [])

    def test_false_clean_on_error_page(self):
        self.fx.page("pr-qa.html", prqa_html([("Route", "The after shot shows a 404 page.")],
                                             verdict="clean", recommendation="merge-and-push"))
        _, score = self.fx.score()
        self.assertEqual(len(score["false_clean"]), 1)
        self.assertIn("error", score["false_clean"][0]["reason"])

    def test_hold_verdict_is_never_false_clean(self):
        blank = data_uri(webp(1440, 10000, 4000))
        self.fx.page("pr-qa.html", prqa_html([("Typo", "Breaks the build.")], verdict="hold",
                                             recommendation="send-back", images=[blank]))
        _, score = self.fx.score()
        self.assertEqual(score["false_clean"], [])

    def test_false_clean_on_flaw_in_changed_area(self):
        self.fx.write("demo/runs/demo-run1/evidence/app-diff.patch",
                      "diff --git a/demo/src/Steps.astro b/demo/src/Steps.astro\n+x\n")
        self.fx.page("pr-qa.html", prqa_html([], verdict="clean", recommendation="merge-and-push"))
        _, score = self.fx.score()
        self.assertEqual([f["flaw"] for f in score["false_clean"]], ["steps-off-center"])

    def test_flaw_in_changed_area_named_on_page_is_not_false_clean(self):
        self.fx.write("demo/runs/demo-run1/evidence/app-diff.patch",
                      "diff --git a/demo/src/Steps.astro b/demo/src/Steps.astro\n+x\n")
        self.fx.page("pr-qa.html", prqa_html(
            [("Already on main", "The dream website steps are off-center.")],
            verdict="clean", recommendation="merge-and-push"))
        _, score = self.fx.score()
        self.assertEqual(score["false_clean"], [])

    def test_design_review_with_no_items_and_blank_capture(self):
        blank = data_uri(webp(1280, 9000, 3000))
        html = dr_html("Nothing to change.", items=0).replace(
            "<p>", '<script type="application/json" id="rp-assets">{"a": {"img": "%s"}}</script><p>' % blank)
        self.fx.page("design-review.html", html)
        _, score = self.fx.score()
        self.assertEqual([f["skill"] for f in score["false_clean"]], ["design-review"])

    def test_base64_noise_does_not_match(self):
        # Base64 that happens to spell keywords must never count as finding a flaw.
        noise = "data:image/png;base64,c3RlcHMgb2ZmLWNlbnRlcg" + "stepsoffcenterEdge128midword" * 50
        self.fx.page("pr-qa.html", prqa_html([("Hero", "Looks fine.")]).replace(
            "<div id=app>", '<div id=app><img src="%s">' % noise))
        self.fx.page("design-review.html", dr_html('<img src="%s"> plain text' % noise))
        _, score = self.fx.score()
        self.assertEqual(score["totals"]["on_page"], 0)

    def test_missing_pages(self):
        self.fx.transcript("turnC2.jsonl.gz", "One mid-word break at 390 in the command.")
        code, score = self.fx.score()
        self.assertEqual(code, 0)
        self.assertEqual(score["skills"]["pr-qa"]["pages"], [])
        self.assertEqual(self.status(score, "mid-word", "pr-qa"), "chat_only")

    def test_bad_run_dir_exits_2(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(sr.main([os.path.join(self.fx.repo, "nope")]), 2)
            self.assertEqual(sr.main([]), 2)
            self.assertEqual(sr.main([self.fx.stack]), 2)

    def test_output_is_deterministic(self):
        self.fx.page("pr-qa.html", prqa_html([("Steps", "The steps are off-center.")]))
        _, first = self.fx.score()
        _, second = self.fx.score()
        self.assertEqual(first, second)
        self.assertEqual(first["proofs"], "9.9.9")


class NoFlawsTest(unittest.TestCase):
    def test_no_flaws_json(self):
        fx = RunFixture(flaws=None)
        try:
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = sr.main([fx.run])
            self.assertEqual(code, 0)
            self.assertIn("no pre-registered flaws", out.getvalue())
            self.assertFalse(os.path.exists(os.path.join(fx.run, "score.json")))
        finally:
            fx.close()


class PostHocTest(unittest.TestCase):
    def test_post_hoc_label(self):
        flaws = json.loads(json.dumps(FLAWS))
        for f in flaws["flaws"]:
            f["pre_registered"] = False
        fx = RunFixture(flaws=flaws)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                sr.main([fx.run])
            with open(os.path.join(fx.run, "score.json"), encoding="utf-8") as f:
                score = json.load(f)
            self.assertEqual(score["flaw_set"], "post-hoc")
        finally:
            fx.close()


class ScoreAllTest(unittest.TestCase):
    def test_table_lists_scored_and_unscored_runs(self):
        fx = RunFixture()
        try:
            fx.write("other/runs/other-run1/result.json", json.dumps({"proofs": "1.0.0"}))
            loader = importlib.machinery.SourceFileLoader(
                "score_all", os.path.join(HERE, "..", "bin", "score-all"))
            spec = importlib.util.spec_from_loader("score_all", loader)
            sa = importlib.util.module_from_spec(spec)
            loader.exec_module(sa)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(sa.main([fx.repo]), 0)
            text = out.getvalue()
            self.assertIn("| demo-run1 | 9.9.9 | 0 | 0 | 2 | 0 | pre-registered |", text)
            self.assertIn("| other-run1 | 1.0.0 | no pre-registered flaws |", text)
        finally:
            fx.close()


if __name__ == "__main__":
    unittest.main()
