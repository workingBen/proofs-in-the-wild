#!/usr/bin/env python3
"""Catch data for the public site: schema, validator and importer.

A catch is one problem a Proofs skill named, shown with the exact words from a
committed page. Stdlib only.

    python3 site-src/catches.py import > site-src/catches.json
    python3 site-src/catches.py check site-src/catches.json
"""
import glob
import html
import json
import os
import re
import sys
from html.parser import HTMLParser

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import privacy  # noqa: E402

SKILLS = ("design-review", "pr-qa")
KINDS = ("planted", "found-after", "found-in-app")
TEXT_FIELDS = ("id", "problem", "quote", "page", "note", "group", "flaw_id")

VERIFICATION = re.compile(
    r"\b(is|are) (fixed|gone|resolved)\b|\bno longer\b|\breads well\b"
    r"|\brender(s)? evenly\b|\breadable at the new\b",
    re.IGNORECASE,
)

# Tags that start a new line of text; inline tags (b, em, span, code...) join with nothing.
BLOCK_TAGS = frozenset((
    "p", "div", "li", "td", "th", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "br",
    "section", "article", "figure", "figcaption", "blockquote", "ul", "ol", "table"))

_FOLD = str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'"})


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=False)
        self.parts = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1
        if tag in BLOCK_TAGS:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag in BLOCK_TAGS:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self._skip:
            self.parts.append(data)

    def handle_entityref(self, name):
        if not self._skip:
            self.parts.append("&%s;" % name)

    def handle_charref(self, name):
        if not self._skip:
            self.parts.append("&#%s;" % name)


def normalize(text):
    return re.sub(r"\s+", " ", text.translate(_FOLD)).strip()


def page_text(raw_html):
    parser = _Text()
    parser.feed(raw_html)
    parser.close()
    text = html.unescape("".join(parser.parts)) + " " + _embedded_text(raw_html)
    return normalize(text)


def _embedded_text(raw_html):
    """Finding rows a pr-qa page draws with JavaScript from its `const DATA = {...}` block.

    Only each finding's title and detail: a quote from the PR title or narrative is not a finding."""
    start = raw_html.find("const DATA = ")
    if start < 0:
        return ""
    try:
        data, _ = json.JSONDecoder().raw_decode(raw_html[start + len("const DATA = "):])
    except ValueError:
        return ""
    parts = []
    for pr in data.get("prs", []) if isinstance(data, dict) else []:
        for f in pr.get("findings", []):
            parts.append("%s %s" % (f.get("title", ""), f.get("detail", "")))
    return " ".join(parts)


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def _flaw_score(root, catch):
    """Return (problem or None) about a planted catch's flaw and score."""
    stack, run_id, flaw_id = catch.get("stack"), catch.get("run_id"), catch.get("flaw_id")
    cid = catch.get("id")
    if not flaw_id:
        return "%s: planted catch has no flaw_id" % cid
    flaws_path = os.path.join(root, stack, "flaws.json")
    if not os.path.isfile(flaws_path):
        return "%s: no flaws.json for stack %s" % (cid, stack)
    ids = [f.get("id") for f in _read_json(flaws_path).get("flaws", [])]
    if flaw_id not in ids:
        return "%s: flaw %s not in %s/flaws.json" % (cid, flaw_id, stack)
    score_path = os.path.join(root, stack, "runs", run_id, "score.json")
    if not os.path.isfile(score_path):
        return "%s: no score.json for run %s" % (cid, run_id)
    for fl in _read_json(score_path).get("flaws", []):
        if fl.get("id") == flaw_id:
            st = fl.get("skills", {}).get(catch.get("skill"), {}).get("status")
            if st != "on_page":
                return "%s: flaw %s is scored %s for %s, not on_page" % (
                    cid, flaw_id, st, catch.get("skill"))
            return None
    return "%s: flaw %s not in the run's score.json" % (cid, flaw_id)


def validate(catches, root):
    problems = []
    seen = set()
    for c in catches:
        cid = c.get("id") or "(no id)"
        if cid in seen:
            problems.append("%s: duplicate id" % cid)
        seen.add(cid)
        for key in ("id", "skill", "stack", "run_id", "proofs", "kind", "problem",
                    "quote", "page", "group"):
            if not c.get(key):
                problems.append("%s: missing %s" % (cid, key))
        if c.get("skill") not in SKILLS:
            problems.append("%s: skill must be one of %s" % (cid, ", ".join(SKILLS)))
        if c.get("kind") not in KINDS:
            problems.append("%s: kind must be one of %s" % (cid, ", ".join(KINDS)))
        if c.get("approved") not in (None, True, False):
            problems.append("%s: approved must be null, true or false" % cid)
        # private patterns, any string field (including nested paths)
        for key, val in _strings(c):
            for hit in privacy.scan_text(val):
                problems.append("%s: private pattern %r in %s" % (cid, hit, key))
        # the page and the quote
        page = c.get("page")
        if page and c.get("skill") in SKILLS:
            base = os.path.basename(page)
            if not (base.startswith(c["skill"]) and base.endswith(".html")):
                problems.append("%s: page %s is not the %s page" % (cid, page, c["skill"]))
            full = os.path.join(root, page)
            if not os.path.isfile(full):
                problems.append("%s: page not found: %s" % (cid, page))
            elif c.get("quote"):
                with open(full, encoding="utf-8", errors="replace") as f:
                    text = page_text(f.read())
                if normalize(c["quote"]) not in text:
                    problems.append("%s: quote not on page %s" % (cid, page))
        if c.get("kind") == "planted" and c.get("stack") and c.get("run_id"):
            p = _flaw_score(root, c)
            if p:
                problems.append(p)
    return problems


def _strings(obj, prefix=""):
    if isinstance(obj, str):
        yield prefix, obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _strings(v, k if not prefix else prefix + "." + k)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v, prefix)


def is_verification(quote):
    return bool(VERIFICATION.search(quote or ""))


def import_scored(root):
    drafts = []
    for score_path in sorted(glob.glob(os.path.join(root, "*", "runs", "*", "score.json"))):
        run_dir = os.path.dirname(score_path)
        stack = os.path.basename(os.path.dirname(os.path.dirname(run_dir)))
        run_id = os.path.basename(run_dir)
        score = _read_json(score_path)
        result_path = os.path.join(run_dir, "result.json")
        proofs = _read_json(result_path).get("proofs") if os.path.isfile(result_path) else None
        flaws_path = os.path.join(root, stack, "flaws.json")
        what = {}
        if os.path.isfile(flaws_path):
            what = {f["id"]: f.get("what", "") for f in _read_json(flaws_path).get("flaws", [])}
        for fl in score.get("flaws", []):
            for skill in SKILLS:
                s = fl.get("skills", {}).get(skill)
                if not s or s.get("status") != "on_page":
                    continue
                if not s.get("where") or not s.get("quote"):
                    flaw = [k for k in ("where", "quote") if not s.get(k)]
                    print("warning: %s: score entry for %s/%s lacks %s; skipped"
                          % (run_id, fl.get("id"), skill, " and ".join(flaw)), file=sys.stderr)
                    continue
                if skill == "pr-qa" and is_verification(s.get("quote")):
                    continue
                catch = {
                    "id": "%s-%s-%s" % (run_id, fl["id"], skill),
                    "skill": skill,
                    "stack": stack,
                    "run_id": run_id,
                    "proofs": proofs,
                    "kind": "planted",
                    "problem": what.get(fl["id"]) or fl["id"],
                    "quote": s["quote"],
                    "page": "%s/runs/%s/pages/%s" % (stack, run_id, s["where"]),
                    "group": fl["id"],
                    "flaw_id": fl["id"],
                    "viewports": list(fl.get("viewports", [])),
                    "approved": None,
                }
                shots = {}
                vps = catch["viewports"]
                if len(vps) == 1:
                    for which in ("before", "after"):
                        rel = "%s/runs/%s/screens/app-%s-%d.png" % (stack, run_id, which, vps[0])
                        if os.path.isfile(os.path.join(root, rel)):
                            shots[which] = rel
                if shots:
                    catch["shots"] = shots
                drafts.append(catch)
    return drafts


def main(argv):
    root = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    if len(argv) >= 2 and argv[1] == "import":
        json.dump(import_scored(root), sys.stdout, indent=2, ensure_ascii=False)
        sys.stdout.write("\n")
        return 0
    if len(argv) >= 3 and argv[1] == "check":
        problems = validate(load(argv[2]), root)
        for p in problems:
            print(p)
        return 1 if problems else 0
    print("usage: catches.py import | check FILE", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
