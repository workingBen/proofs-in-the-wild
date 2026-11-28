#!/usr/bin/env python3
"""Build the public site into docs/ from site-src/catches.json and the run folders.

    python3 site-src/build.py [--root DIR]

Writes docs/index.html, docs/skills/{design-review,pr-qa,working-log}.html,
docs/how-we-test.html, docs/site.css and docs/.nojekyll. Never touches docs/superpowers/.
Every page is rendered in memory and scanned with privacy.scan_text first; on any hit,
nothing is written and the exit code is 1. Stdlib only. Layout is deliberately minimal here.
"""
import html
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import catches as cat  # noqa: E402
import privacy  # noqa: E402

REPO = "https://github.com/workingBen/proofs-in-the-wild"
KIND_LABEL = {"planted": "Planted flaw", "found-after": "Found after the build",
              "found-in-app": "Found in the app"}
SKILL_TITLE = {"design-review": "Design review", "pr-qa": "PR QA", "working-log": "Working log"}
SKILL_BLURB = {
    "design-review": "Shows rendered options for a layout or visual change before it is built, "
                     "and reports what it finds on the page.",
    "pr-qa": "Checks a pull request by showing the change in the running app, before and after.",
    "working-log": "Keeps one page that holds what is waiting on the person, what was checked "
                   "and what was decided, so a session can be followed without reading a terminal.",
}

CSS = """\
:root { color-scheme: light dark; }
body { font-family: system-ui, -apple-system, "Segoe UI", sans-serif; font-size: 18px;
  line-height: 1.6; max-width: 56rem; margin: 0 auto; padding: 1rem; }
h1 { font-size: 36px; line-height: 1.2; }
h2 { font-size: 26px; }
h3 { font-size: 20px; }
nav a { margin-right: 1rem; }
table { border-collapse: collapse; width: 100%; }
th, td { text-align: left; padding: 0.4rem 0.6rem; border-bottom: 1px solid #8884; }
figure { margin: 1rem 0; }
figure img { max-width: 100%; height: auto; border: 1px solid #8886; }
blockquote { margin: 0.5rem 0; padding-left: 1rem; border-left: 4px solid #8886; }
.small { font-size: 16px; }
"""


def esc(s):
    return html.escape(str(s), quote=True)


def page(title, body, depth=0):
    up = "../" * depth
    nav = ('<nav><a href="%sindex.html">Home</a><a href="%sskills/design-review.html">Design review</a>'
           '<a href="%sskills/pr-qa.html">PR QA</a><a href="%sskills/working-log.html">Working log</a>'
           '<a href="%show-we-test.html">How we test</a></nav>' % ((up,) * 5))
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            '<title>%s</title><link rel="stylesheet" href="%ssite.css"></head>\n'
            '<body>%s<main>%s</main></body></html>\n' % (esc(title), up, nav, body))


def catch_figure(c):
    """The image(s) for one catch: before and after, or the Proofs page crop."""
    base = "../assets/catches/" + c["id"]
    alt = c["problem"]
    if c.get("page_box"):
        return ('<figure><img src="%s-page.jpg" alt="%s"><figcaption class="small">'
                "What the Proofs page said</figcaption></figure>" % (base, esc(alt)))
    return ('<figure><img src="%s-before.jpg" alt="Before: %s"><figcaption class="small">Before'
            '</figcaption></figure><figure><img src="%s-after.jpg" alt="After: %s">'
            '<figcaption class="small">After</figcaption></figure>' % (base, esc(alt), base, esc(alt)))


def catch_block(c):
    return ('<article id="%s"><h3>%s</h3><p class="small">%s on %s, Proofs %s. %s</p>'
            "<blockquote>%s</blockquote>%s"
            '<p class="small"><a href="%s/blob/main/%s">The page Proofs wrote</a></p></article>' % (
                esc(c["id"]), esc(c["problem"]), esc(SKILL_TITLE[c["skill"]]), esc(c["stack"]),
                esc(c["proofs"]), esc(KIND_LABEL.get(c["kind"], c["kind"])), esc(c["quote"]),
                catch_figure(c), REPO, esc(c["page"])))


def skill_page(skill, approved):
    mine = [c for c in approved if c["skill"] == skill]
    body = "<h1>%s</h1><p>%s</p>" % (esc(SKILL_TITLE[skill]), esc(SKILL_BLURB[skill]))
    if mine:
        body += "<h2>What it caught</h2>" + "".join(catch_block(c) for c in mine)
    return page(SKILL_TITLE[skill], body, depth=1)


def index_page(n):
    def stat(anchor, num, label):
        return '<li><a href="how-we-test.html#%s"><strong>%d</strong> %s</a></li>' % (anchor, num, label)
    body = ("<h1>Proofs in the wild</h1><p>Proofs skills, run on real web projects, with every "
            "problem they named shown next to the exact words they wrote.</p><ul>%s%s%s</ul>"
            '<h2>The skills</h2><ul><li><a href="skills/design-review.html">Design review</a></li>'
            '<li><a href="skills/pr-qa.html">PR QA</a></li>'
            '<li><a href="skills/working-log.html">Working log</a></li></ul>' % (
                stat("stacks", n["stacks"], "stacks completed"),
                stat("problems", n["problems"], "problems caught"),
                stat("runs", n["runs"], "runs")))
    return page("Proofs in the wild", body)


def how_we_test_page(n, rows):
    trs = "".join(
        "<tr><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>" % (
            esc(r["run_id"]), esc(r["stack"]), esc(r["proofs"]),
            "completed" if r["completed"] else "did not complete", esc(r["detection"]),
            '<a href="%s">pull request</a>' % esc(r["pr"]) if r["pr"] else "none")
        for r in rows)
    body = (
        "<h1>How we test</h1>"
        '<h2 id="stacks">Stacks: %d</h2><p>A stack counts once it has a run in which every skill '
        "passed. Each stack is a different web framework.</p>"
        '<h2 id="problems">Problems caught: %d</h2><p>Each problem counts once, however many runs '
        "or skills reported it, and only after a person approved it for this site.</p>"
        '<h2 id="runs">Runs: %d</h2><p>Every run folder in the repository, whether or not it '
        "completed.</p><table><tr><th>Run</th><th>Stack</th><th>Proofs</th><th>Result</th>"
        "<th>Detection</th><th>Change</th></tr>%s</table>" % (
            n["stacks"], n["problems"], n["runs"], trs))
    return page("How we test", body)


def render(root):
    catches = cat.load(os.path.join(root, "site-src", "catches.json"))
    approved = [c for c in catches if c.get("approved") is True]
    n = cat.counts(catches, root)
    files = {
        "index.html": index_page(n),
        "how-we-test.html": how_we_test_page(n, cat.runs_table(root)),
        "site.css": CSS,
    }
    for skill in SKILL_TITLE:
        files["skills/%s.html" % skill] = skill_page(skill, approved)
    missing = []
    for c in approved:
        names = ["%s-page.jpg" % c["id"]] if c.get("page_box") else [
            "%s-before.jpg" % c["id"], "%s-after.jpg" % c["id"]]
        for name in names:
            if not os.path.isfile(os.path.join(root, "docs", "assets", "catches", name)):
                missing.append(name)
    return files, n, missing


def main(argv):
    args = argv[1:]
    root = os.path.abspath(os.path.join(HERE, ".."))
    if len(args) == 2 and args[0] == "--root":
        root = os.path.abspath(args[1])
    elif args:
        print("usage: build.py [--root DIR]", file=sys.stderr)
        return 2
    files, n, missing = render(root)
    bad = ["docs/%s: private pattern %r" % (name, hit)
           for name, text in files.items() for hit in privacy.scan_text(text)]
    bad += ["missing image docs/assets/catches/%s" % m for m in missing]
    if bad:
        for b in bad:
            print(b)
        print("build refused: nothing written")
        return 1
    docs = os.path.join(root, "docs")
    for name, text in files.items():
        path = os.path.join(docs, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
    open(os.path.join(docs, ".nojekyll"), "a").close()
    print("stacks %d, problems %d, runs %d" % (n["stacks"], n["problems"], n["runs"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
