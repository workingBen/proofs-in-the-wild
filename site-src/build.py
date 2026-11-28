#!/usr/bin/env python3
"""Build the public site into docs/ from site-src/catches.json and the run folders.

    python3 site-src/build.py [--root DIR]

Writes docs/index.html, docs/skills/{design-review,pr-qa,working-log}.html,
docs/how-we-test.html, docs/site.css, docs/site.js and docs/.nojekyll, and rewrites the
numbers between README.md's <!-- counts:start --> / <!-- counts:end --> markers (and the
badges between <!-- badges:start --> / <!-- badges:end -->) when README.md has them.
Never touches docs/superpowers/. Every page is rendered in memory and scanned with
privacy.scan_text first; on any hit, nothing is written and the exit code is 1. Stdlib only.

The design is the owner's pick from the T5 design review: Home "Step up" (three phones on
desktop, a sweeping before/after slider on a phone), skill pages "Bold" with restrained motion.
"""
import glob
import html
import json
import os
import re
import struct
import sys
from urllib.parse import quote as urlquote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import catches as cat  # noqa: E402
import privacy  # noqa: E402

REPO = "https://github.com/workingBen/proofs-in-the-wild"
SITE = "https://workingben.github.io/proofs-in-the-wild"
PROOFS = "https://github.com/workingBen/proofs"
FONTS = ("https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1"
         "&family=JetBrains+Mono:wght@400;600&display=swap")
KIND_LABEL = {"planted": "Planted flaw", "found-after": "Found after the build",
              "found-in-app": "Found in the app"}
KIND_ORDER = {"planted": 0, "found-after": 1, "found-in-app": 2}
SKILL_TITLE = {"design-review": "Design review", "pr-qa": "PR QA", "working-log": "Working log"}
SKILL_BLURB = {
    "design-review": "Shows rendered options for a layout or visual change before it is built, "
                     "and reports what it finds on the page.",
    "pr-qa": "Checks a pull request by showing the change in the running app, before and after.",
    "working-log": "Keeps one page that holds what is waiting on the person, what was checked "
                   "and what was decided, so a session can be followed without reading a terminal.",
}
STACK_NAME = {"angular": "Angular", "astro": "Astro", "django": "Django", "nextjs": "Next.js",
              "rails": "Rails", "react-router": "React Router", "sveltekit": "SvelteKit", "vue": "Vue"}
# design-review's pictures are the problem and the fix; pr-qa's are the app before and after
# the pull request, so its "after" is usually where the problem is.
SHOT_LABEL = {"pr-qa": ("Before the agent's PR", "After the agent's PR")}
# PR QA catches show what PR QA found (design review 2, option C): the After large with the
# finding outlined and the rest grayed, a "PR QA found" note in the margin beside it, Proofs'
# own words in a strip above, and a small Before under it. A catch's `found` box (and
# `found_before`, when the problem was already on main) is in page pixels, like `box`.
FOUND_LABEL = "PR QA found"
FOUND_MAX_H = 640

# The hero: the owner's pick at the T5 stills checkpoint.
HERO = {
    "id": "react-router-run1-20261125-1426-pricing-cramped-phone-design-review",
    "label": ("A real catch in three frames. Before: three pricing cards squeezed side by side "
              "on a phone. Proofs wrote: %s After: one pricing card per row."),
    "slider": ("Before and after on a phone. Before: three pricing cards squeezed side by side. "
               "After: one pricing card per row. Drag, or use the arrow keys, to compare."),
}
# One catch per skill row on Home, with the captions accepted in the design review. The
# hero's own catch is not repeated below it.
HOME_ROWS = {
    "design-review": ("react-router-run1-20261125-1426-hero-phone-design-review",
                      ("Before.", "The headline wraps to five lines on a phone."),
                      ("After.", "The headline fits in three lines.")),
    "pr-qa": ("rails-run1-20261123-1513-card-titles-break-pr-qa",
              ("Before the agent's PR.", "Eight short feature labels."),
              ("After the agent's PR.", "“authenticat / ion” breaks mid-word.")),
}

ARROW = ('<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10h12M11 5l5 5-5 5" fill="none" '
         'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
DOC_ICON = ('<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 2.5h7l3.5 3.5v11.5h-10.5z '
            'M12 2.5v3.5h3.5 M7.5 10h5 M7.5 13h5" fill="none" stroke="currentColor" stroke-width="1.6" '
            'stroke-linejoin="round"/></svg>')
PLAY = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 4.5v15l12-7.5z" fill="currentColor"/></svg>'
WHY_VIDEO = "https://youtu.be/vhbTctIpmG4"
# Ben's other Claude Code plugins, shown as looping muted videos (design review 2, item 4: video
# for weight; the GIF stays only as the fallback inside the element).
OTHER_WORK = [
    {"name": "Host Headroom", "file": "host-headroom", "dark": True, "w": 960, "h": 540,
     "site": "https://workingben.github.io/host-headroom/", "repo": "https://github.com/workingBen/host-headroom",
     "gif": "https://workingben.github.io/host-headroom/assets/shots/hero.gif",
     "desc": "One read-only command that tells you whether another AI coding agent fits on this machine, "
             "names exactly why, and prints the fix.",
     "alt": "Host Headroom in the terminal and its web dashboard, freeing room for another agent one "
            "printed fix at a time."},
    {"name": "Tap to Fix", "file": "tap-to-fix", "dark": False, "w": 1040, "h": 584,
     "site": "https://workingben.github.io/tap-to-fix/", "repo": "https://github.com/workingBen/tap-to-fix",
     "gif": "https://workingben.github.io/tap-to-fix/assets/hero.gif",
     "desc": "Your reviewers tap the live site on their phone and say what to fix. Claude Code fixes each "
             "comment and tells them when it's done.",
     "alt": "A reviewer taps a spot on a live page on their phone and says what to fix; the fix comes back "
            "exactly as they asked."},
]
KNOB = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 7l-5 5 5 5M15 7l5 5-5 5" fill="none" '
        'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def esc(s):
    return html.escape(str(s), quote=True)


def stack_name(stack):
    return STACK_NAME.get(stack, stack.replace("-", " ").title())


def run_label(run_id):
    m = re.search(r"-run(\d+)-", run_id)
    if m:
        return "Run %s" % m.group(1)
    if "-hand-" in run_id:
        return "Hand run"
    if "-rerun-" in run_id:
        return "Rerun"
    return run_id


def blob(path):
    return "%s/blob/main/%s" % (REPO, urlquote(path))


def evidence(path, up="../"):
    """Link to a committed evidence file. HTML pages are republished by the Pages workflow under
    view/<repo path> so they display as web pages; everything else stays a GitHub blob link."""
    if path.endswith(".html"):
        return up + "view/" + urlquote(path)
    return blob(path)


def jpeg_size(path):
    """(width, height) of a JPEG, or None if the file is not one."""
    try:
        with open(path, "rb") as f:
            d = f.read()
    except OSError:
        return None
    if d[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(d):
        if d[i] != 0xFF:
            return None
        m = d[i + 1]
        seg = struct.unpack(">H", d[i + 2:i + 4])[0]
        if m in (0xC0, 0xC1, 0xC2):
            h, w = struct.unpack(">HH", d[i + 5:i + 9])
            return w, h
        i += 2 + seg
    return None


class Ctx:
    """What every page needs: the root, approved catches and image sizes."""

    def __init__(self, root, approved):
        self.root = root
        self.approved = approved
        self.by_id = {c["id"]: c for c in approved}

    def img(self, name, alt, cls="", up="", lazy=True):
        size = jpeg_size(os.path.join(self.root, "docs", "assets", "catches", name))
        dims = ' width="%d" height="%d"' % size if size else ""
        return '<img%s src="%sassets/catches/%s" alt="%s"%s%s decoding="async">' % (
            ' class="%s"' % cls if cls else "", up, esc(name), esc(alt), dims,
            ' loading="lazy"' if lazy else "")

    def is_land(self, c):
        size = jpeg_size(os.path.join(self.root, "docs", "assets", "catches", "%s-before.jpg" % c["id"]))
        return not size or size[0] > size[1]


def header(current, up):
    links = [("index.html", "Home")] + [("skills/%s.html" % s, t) for s, t in SKILL_TITLE.items()] + [
        ("how-we-test.html", "How we test")]
    nav = "".join('<a href="%s%s"%s>%s</a>' % (up, href, ' aria-current="page"' if href == current else "", t)
                  for href, t in links)
    return ('<header class="top"><a class="logo" href="%sindex.html" aria-label="Proofs in the Wild, home">'
            'pro<i>o</i>fs</a><nav aria-label="Site">%s</nav></header>' % (up, nav))


def label_cells(html):
    """Give every table cell its column name, so the phone layout can stack rows."""
    def one(m):
        t = m.group(0)
        heads = re.findall(r"<th>(.*?)</th>", t)
        out, i = [], 0
        for row in t.split("<tr>"):
            if "<td" in row:
                n = [0]
                def cell(c):
                    h = heads[n[0]] if n[0] < len(heads) else ""
                    n[0] += 1
                    return '<td data-l="%s"' % h
                row = re.sub(r"<td(?=[ >])", cell, row)
            out.append(row)
        return "<tr>".join(out)
    return re.sub(r"<table>.*?</table>", one, html, flags=re.S)


def page(title, current, band_inner, body, depth=0, description=""):
    up = "../" * depth
    body = label_cells(body)
    desc = description or ("Proofs skills, run on real web projects, with every problem they named "
                           "shown next to the exact words they wrote.")
    return (
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>%s</title><meta name="description" content="%s">'
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link rel="stylesheet" href="%s">'
        '<link rel="stylesheet" href="%ssite.css"></head>\n'
        '<body><a class="skip" href="#main">Skip to the content</a>'
        '<div class="band"><div class="in">%s%s</div></div>\n'
        '<main id="main">%s</main>\n'
        '<footer class="foot"><div class="in"><span>Proofs in the Wild</span>'
        '<a href="%s">Source and evidence on GitHub</a><a href="%s">Proofs</a></div></footer>\n'
        '<script src="%ssite.js" defer></script></body></html>\n' % (
            esc(title), esc(desc), esc(FONTS), up, header(current, up), band_inner, body,
            REPO, PROOFS, up))


def quote_html(c):
    """The quote, escaped, with the catch's `mark` phrase (or the whole quote) highlighted."""
    q, mark = c["quote"], c.get("mark") or ""
    i = q.find(mark) if mark else -1
    if i < 0:
        return "<mark>%s</mark>" % esc(q)
    return "%s<mark>%s</mark>%s" % (esc(q[:i]), esc(mark), esc(q[i + len(mark):]))


def source_line(c):
    return "%s on %s, %s" % (SKILL_TITLE[c["skill"]], stack_name(c["stack"]), run_label(c["run_id"]).lower())


# ---------------------------------------------------------------- Found callouts

def _crop(c, which):
    return (c.get("box_after") if which == "after" else None) or c.get("box") or {}


def found_style(c, which="after"):
    """The CSS custom properties that place a catch's found box (and its line) on one shot, as
    percentages of that shot's crop, or "" when the catch has no box for it."""
    f = c.get("found" if which == "after" else "found_before")
    cb = _crop(c, which)
    if not f or not cb.get("w") or not cb.get("h"):
        return ""
    x, y = 100.0 * (f["x"] - cb["x"]) / cb["w"], 100.0 * (f["y"] - cb["y"]) / cb["h"]
    w, h = 100.0 * f["w"] / cb["w"], 100.0 * f["h"] / cb["h"]
    out = "--x:%.2f%%;--y:%.2f%%;--w:%.2f%%;--h:%.2f%%" % (x, y, w, h)
    line = c.get("found_line") if which == "after" else None
    if line:
        out += ";--lx:%.2f%%;--ly:%.2f%%" % (100.0 * (line["x"] - cb["x"]) / cb["w"],
                                            100.0 * (line["y"] - cb["y"]) / cb["h"])
    else:
        out += ";--ly:%.2f%%" % (y + h / 2)
    if which == "after" and c.get("found_bx") is not None:
        out += ";--bx:%.2f%%" % (100.0 * (c["found_bx"] - cb["x"]) / cb["w"])
    return out


def found_layer(ctx, name, alt, layer, style, up, extra=""):
    """One shot as a layer: the picture, plus the box and the gray veil around it when `style`.
    `extra` (the leader line) rides the same layer, so Show before hides it with the box."""
    box = '<span class="vw" aria-hidden="true"><span class="fbox"></span></span>' if style else ""
    return '<span class="%s"%s>%s%s%s</span>' % (layer, ' style="%s"' % style if style else "",
                                                 ctx.img(name, alt, up=up), box, extra if style else "")


def strip_html(c, up=""):
    """Proofs' own words for a catch, as one line above the shots."""
    nq = ' class="nq"' if c["quote"][:1] in "\"'\u201c\u2018" else ""
    return ('<div class="mid strip"><span class="lab">Proofs wrote</span><q%s>%s</q><a class="ev" href="%s">%s'
            'The page Proofs wrote</a></div>' % (nq, quote_html(c), esc(evidence(c["page"], up)), DOC_ICON))


def found_html(ctx, c, up, after_cap, before_cap, toggle):
    """The After, large, with the finding outlined and the note beside it; then the small Before."""
    bname, aname = "%s-before.jpg" % c["id"], "%s-after.jpg" % c["id"]
    size = jpeg_size(os.path.join(ctx.root, "docs", "assets", "catches", aname)) or (720, 460)
    cap_w = min(size[0], FOUND_MAX_H * size[0] / size[1])
    style = found_style(c)
    note = c.get("found_note") or c["problem"]
    lines = ""
    if style:
        lines = '<span class="lk" aria-hidden="true"></span>'
        if c.get("found_line"):
            lines += '<span class="lk lkv" aria-hidden="true"></span>'
    on_main = c.get("found_on_main")
    a_alt = "%s, the finding outlined: %s" % (after_cap[0], note)
    b_alt = "%s: %s" % (before_cap[0], c["problem"])
    if toggle:
        tid = "tg-" + c["id"]
        shot = ('<div class="wipe">%s%s</div>' % (
            found_layer(ctx, bname, "", "w0", found_style(c, "before"), up),
            found_layer(ctx, aname, a_alt, "w1", style, up, lines)))
        cap = ('<figcaption><span class="lb-a"><b>%s.</b>%s</span><span class="lb-b"><b>%s.</b></span>'
               '<label class="tg" for="%s"><input class="tgi" type="checkbox" id="%s"><span class="lb-a">'
               'Show before</span><span class="lb-b">Show after</span></label></figcaption>' % (
                   esc(after_cap[0]), esc(after_cap[1]), esc(before_cap[0]), esc(tid), esc(tid)))
    else:
        shot = found_layer(ctx, aname, a_alt, "w1", style, up, lines)
        cap = '<figcaption><b>%s.</b>%s</figcaption>' % (esc(after_cap[0]), esc(after_cap[1]))
    after = ('<figure class="fd-fig%s"><div class="fd"%s><div class="fshot" style="--cw:%dpx">%s</div>'
             '<p class="fnote"><span class="fi"><b>%s</b>%s</span></p></div>%s</figure>' % (
                 " fdt" if toggle else "", ' style="%s"' % style if style else "", round(cap_w), shot,
                 FOUND_LABEL, esc(note), cap))
    bstyle = found_style(c, "before")
    before = ('<figure class="fbef"><div class="fshot">%s</div><figcaption><b>%s.</b>%s</figcaption></figure>' % (
        found_layer(ctx, bname, b_alt, "w0s", bstyle, up), esc(before_cap[0]), esc(before_cap[1])))
    return after + before, on_main


# ---------------------------------------------------------------- Home

def hero_html(ctx):
    c = ctx.by_id.get(HERO["id"])
    if not c or c.get("page_box"):
        return ""
    before, after = "%s-before.jpg" % c["id"], "%s-after.jpg" % c["id"]
    size = jpeg_size(os.path.join(ctx.root, "docs", "assets", "catches", after)) or (780, 960)
    src = source_line(c)
    phones = (
        '<div class="ph" role="img" aria-label="%s">'
        '<div class="phone p1"><span class="tag">Before</span>%s</div>'
        '<div class="phone p2"><span class="tag">Proofs wrote</span><div class="said"><q>%s</q>'
        '<span class="src">%s</span></div></div>'
        '<div class="phone p3"><span class="tag">After</span>%s</div></div>' % (
            esc(HERO["label"] % c["quote"]), ctx.img(before, "", lazy=False), esc(c["quote"]), esc(src),
            ctx.img(after, "", lazy=False)))
    slider = (
        '<div class="mhero"><div class="ba" data-ba style="--p:.97;aspect-ratio:%d/%d" role="slider" '
        'tabindex="0" aria-label="%s" aria-valuemin="0" aria-valuemax="100" aria-valuenow="3" '
        'aria-valuetext="3%% after">%s%s<span class="ba-lbl l">Before</span><span class="ba-lbl r">After</span>'
        '<span class="ba-line" aria-hidden="true"><span class="ba-knob">%s</span></span></div>'
        '<p class="baq"><b>Proofs wrote</b><q>%s</q><span>%s</span></p></div>' % (
            size[0], size[1], esc(HERO["slider"]), ctx.img(before, "", "ba-b", lazy=False),
            ctx.img(after, "", "ba-a", lazy=False), KNOB, esc(c["quote"]), esc(src)))
    return phones + slider


def home_row(ctx, skill, first):
    mine = [c for c in ctx.approved if c["skill"] == skill]
    row = HOME_ROWS.get(skill)
    c = ctx.by_id.get(row[0]) if row else None
    if c is None or c.get("page_box"):
        c = next((x for x in mine if not x.get("page_box")), None)
        row = (None, ("Before.", ""), ("After.", ""))
    figs = ""
    if c is not None and skill == "pr-qa":
        (b1, b2), (a1, a2) = row[1], row[2]
        body, _ = found_html(ctx, c, "", (a1.rstrip("."), " " + a2 if a2 else ""),
                             (b1.rstrip("."), " " + b2 if b2 else ""), toggle=False)
        figs = '<div class="found">%s%s</div>' % (strip_html(c), body)
        where = '<p class="muted">%s, %s</p>' % (esc(stack_name(c["stack"])), esc(run_label(c["run_id"]).lower()))
    elif c is not None:
        (b1, b2), (a1, a2) = row[1], row[2]
        figs = ('<div class="duo"><figure>%s<figcaption><b>%s</b> %s</figcaption></figure>'
                '<figure>%s<figcaption><b>%s</b> %s</figcaption></figure></div>' % (
                    ctx.img("%s-before.jpg" % c["id"], "%s %s" % (b1, b2 or c["problem"])), esc(b1), esc(b2),
                    ctx.img("%s-after.jpg" % c["id"], "%s %s" % (a1, a2 or c["problem"])), esc(a1), esc(a2)))
        where = '<p class="muted">%s, %s</p>' % (esc(stack_name(c["stack"])), esc(run_label(c["run_id"]).lower()))
    if c is None:
        where = "<p></p>"
    n = len(mine)
    return ('<section class="sk" aria-labelledby="sk-%s"><div class="in">%s<h2 id="sk-%s">%s</h2>'
            '<p class="intro">%s</p>%s<div class="catch">%s<a class="more" href="skills/%s.html">'
            'See all %d catch%s %s</a></div></div></section>' % (
                skill, '<p class="eyebrow">The skills</p>' if first else "", skill, esc(SKILL_TITLE[skill]),
                esc(SKILL_BLURB[skill]), figs, where, skill, n, "" if n == 1 else "es", ARROW))


def index_page(ctx, n):
    def stat(anchor, num, label):
        return ('<li><a href="how-we-test.html#%s"><strong>%d</strong><span>%s</span></a></li>'
                % (anchor, num, label))
    band = ('<div class="hd"><div class="hx"><h1>Proofs in the <i>wild</i></h1><p class="lede">Proofs '
            'skills, run on real web projects, with every problem they named shown next to the exact '
            'words they wrote.</p></div>%s</div>' % hero_html(ctx))
    body = ('<div class="statband"><div class="in"><ul class="stats">%s%s%s</ul></div></div>' % (
        stat("stacks", n["stacks"], "stacks tested"), stat("problems", n["problems"], "problems caught"),
        stat("runs", n["runs"], "runs")))
    finders = [s for s in SKILL_TITLE if s != "working-log"]
    body += "".join(home_row(ctx, s, i == 0) for i, s in enumerate(finders))
    body += ('<section class="in wl" aria-labelledby="sk-wl"><div><h2 id="sk-wl">Working log</h2><p>%s</p></div>'
             '<a class="more" href="skills/working-log.html">See how every run used it %s</a></section>' % (
                 esc(SKILL_BLURB["working-log"]), ARROW))
    body += ('<section class="band how" aria-labelledby="how-h"><div class="in"><p class="eyebrow">How we test</p>'
             '<h2 id="how-h">Every number traces to a run</h2><p>How a run works, how it is graded, every '
             'run in one table, and what Proofs missed.</p><a class="more" href="how-we-test.html">'
             'Read how we test %s</a></div></section>' % ARROW)
    body += why_html() + other_work_html()
    return page("Proofs in the Wild", "index.html", band, body)


def why_html():
    size = (1280, 720)
    return (
        '<section class="in why" aria-labelledby="why-h"><div><p class="eyebrow">Why I built this</p>'
        '<h2 id="why-h">Tested in the wild, so it works for you</h2><p class="t">I\'m Ben Pellow. I build with '
        'AI coding agents every day, and I made Proofs so I could see their work instead of reading every '
        'line. Before Proofs reaches anyone else, I run it here on real projects. Every miss it makes becomes '
        'a fix in the next release.</p><a class="btn" href="%s">%sWatch why I built it</a></div>'
        '<figure><a class="vt" href="%s" aria-label="Watch on YouTube: Stress-free agent management, why I '
        'built Proofs and Tap to Fix"><img src="assets/why-thumb.jpg" alt="" width="%d" height="%d" '
        'loading="lazy" decoding="async"></a><figcaption class="vcap">Stress-free agent management: why I built '
        'Proofs and Tap to Fix. On YouTube.</figcaption></figure></section>' % (
            WHY_VIDEO, PLAY, WHY_VIDEO, size[0], size[1]))


def video_html(p):
    """A muted looping video that plays like a GIF. site.js swaps in the dark file and poster in dark
    mode, and shows the still poster when the reader asks for reduced motion."""
    base = "assets/other/%s" % p["file"]
    dark = (' data-dark-src="%s-dark.mp4" data-dark-poster="%s-dark-poster.jpg"' % (base, base)) if p["dark"] else ""
    return ('<video class="ow-v" autoplay muted loop playsinline preload="metadata" poster="%s-poster.jpg" '
            'width="%d" height="%d" aria-label="%s"%s><source src="%s.mp4" type="video/mp4">'
            '<img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></video>' % (
                base, p["w"], p["h"], esc(p["alt"]), dark, base, esc(p["gif"]), esc(p["alt"]), p["w"], p["h"]))


def other_work_html():
    rows = "".join(
        '<div class="row%s"><div class="vid">%s</div><div><p class="kind">Claude Code plugin</p>'
        '<h3 class="owh">%s</h3><p class="d">%s</p><div class="links"><a class="btn" href="%s">See the site %s</a>'
        '<a class="more" href="%s">Source on GitHub</a></div></div></div>' % (
            " flip" if i % 2 else "", video_html(p), esc(p["name"]), esc(p["desc"]), esc(p["site"]), ARROW,
            esc(p["repo"])) for i, p in enumerate(OTHER_WORK))
    return ('<section class="in ow" aria-labelledby="ow-h"><p class="eyebrow">More from me</p>'
            '<h2 id="ow-h">Check out my other work</h2>%s</section>' % rows)


# ---------------------------------------------------------------- Skill pages

def entry(ctx, c):
    up = "../"
    before_lbl, after_lbl = SHOT_LABEL.get(c["skill"], ("Before", "After"))
    meta = '<p class="meta"><span class="k">%s</span><span>%s</span><span>Proofs %s</span><span>%s</span></p>' % (
        esc(stack_name(c["stack"])), esc(run_label(c["run_id"])), esc(c["proofs"]),
        esc(KIND_LABEL.get(c["kind"], c["kind"])))
    # A quote that opens with its own quotation mark gets no second pair around it.
    nq = ' class="nq"' if c["quote"][:1] in "\"'\u201c\u2018" else ""
    mid = ('<div class="mid"><span class="lab">Proofs wrote</span><q%s>%s</q><a class="ev" href="%s">%s'
           'The page Proofs wrote</a></div>' % (nq, quote_html(c), esc(evidence(c["page"], up)), DOC_ICON))
    if c["skill"] == "pr-qa" and not c.get("page_box"):
        on_main = c.get("found_on_main")
        body, _ = found_html(ctx, c, up, (after_lbl, " Still there." if on_main else ""),
                             (before_lbl, " Already there." if on_main else ""), toggle=True)
        trip = '<div class="found">%s%s</div>' % (strip_html(c, up), body)
    elif c.get("page_box"):
        trip = '<div class="trip page">%s<figure>%s<figcaption>The Proofs page</figcaption></figure></div>' % (
            mid, ctx.img("%s-page.jpg" % c["id"], "The Proofs page: %s" % c["quote"], up=up))
    else:
        bname, aname = "%s-before.jpg" % c["id"], "%s-after.jpg" % c["id"]
        tid = "tg-" + c["id"]
        trip = (
            '<div class="trip%s"><figure>%s<figcaption>%s</figcaption></figure>%s'
            '<figure class="aft"><div class="wipe">%s%s</div><figcaption><span class="lb-a">%s</span>'
            '<span class="lb-b">%s</span><label class="tg" for="%s"><input class="tgi" type="checkbox" id="%s">'
            '<span class="lb-a">Show before</span><span class="lb-b">Show after</span></label></figcaption></figure>'
            '</div>' % (
                " land" if ctx.is_land(c) else "",
                ctx.img(bname, "%s: %s" % (before_lbl, c["problem"]), up=up), esc(before_lbl), mid,
                ctx.img(bname, "", "w0", up=up), ctx.img(aname, "%s: %s" % (after_lbl, c["problem"]), "w1", up=up),
                esc(after_lbl), esc(before_lbl), esc(tid), esc(tid)))
    return '<article class="entry" id="%s" data-stack="%s">%s<h3>%s</h3>%s</article>' % (
        esc(c["id"]), esc(c["stack"]), meta, esc(c["problem"]), trip)


def skill_band(skill):
    return '<div class="phd"><h1>%s</h1><p class="lede">%s</p></div>' % (
        esc(SKILL_TITLE[skill]), esc(SKILL_BLURB[skill]))


def skill_page(ctx, skill):
    mine = sorted((c for c in ctx.approved if c["skill"] == skill),
                  key=lambda c: (c["id"] != HERO["id"], KIND_ORDER.get(c["kind"], 9)))
    stacks = sorted({c["stack"] for c in mine}, key=stack_name)
    rail = '<li><a href="#" data-stack="" aria-current="true">All <span>%d</span></a></li>' % len(mine)
    rail += "".join('<li><a href="#stack-%s" data-stack="%s">%s <span>%d</span></a></li>' % (
        esc(s), esc(s), esc(stack_name(s)), sum(1 for c in mine if c["stack"] == s)) for s in stacks)
    body = ('<div class="in layout"><nav class="side" aria-label="Filter by stack" data-filter><h2>Stack</h2>'
            '<ul>%s</ul></nav><div><p class="eyebrow" style="margin-bottom:24px">What it caught</p>%s</div></div>'
            % (rail, "".join(entry(ctx, c) for c in mine)))
    return page("%s · Proofs in the Wild" % SKILL_TITLE[skill], "skills/%s.html" % skill,
                skill_band(skill), body, depth=1, description=SKILL_BLURB[skill])


def _skill_result(result, skill):
    for key in ("results", "skills", "pass"):
        d = result.get(key) if isinstance(result, dict) else None
        if isinstance(d, dict) and skill in d:
            v = d[skill]
            if isinstance(v, dict):
                v = v.get("pass")
            if isinstance(v, bool):
                return "pass" if v else "fail"
            return str(v)
    return "not run"


def working_log_page(ctx):
    rows = []
    for run_dir in sorted(glob.glob(os.path.join(ctx.root, "*", "runs", "*"))):
        if not os.path.isdir(run_dir):
            continue
        stack = os.path.basename(os.path.dirname(os.path.dirname(run_dir)))
        run_id = os.path.basename(run_dir)
        rp = os.path.join(run_dir, "result.json")
        try:
            with open(rp, encoding="utf-8") as f:
                result = json.load(f)
        except (OSError, ValueError):
            result = {}
        res = _skill_result(result, "working-log")
        pages = sorted(glob.glob(os.path.join(run_dir, "pages", "session*.html")))
        links = " ".join('<a href="%s">%s</a>' % (
            esc(evidence(os.path.relpath(p, ctx.root).replace(os.sep, "/"))),
            esc(os.path.basename(p))) for p in pages) or "not kept"
        rows.append("<tr><td>%s</td><td>%s</td><td class=\"%s\">%s</td><td>%s</td></tr>" % (
            esc(stack_name(stack)), esc(run_id), "ok" if res.startswith("pass") else "no", esc(res), links))
    body = ('<div class="in prose"><h2>How every run used it</h2><p>Every run starts by asking for a working '
            'log. It is how the session talks to its developer, not a problem-finder, so it has no gallery '
            'and adds nothing to the problems caught. Each run\'s session page, where one was kept, is '
            'linked below as the run committed it.</p><div class="tablewrap"><table><tr><th>Stack</th>'
            '<th>Run</th><th>Working log</th><th>Session page</th></tr>%s</table></div></div>' % "".join(rows))
    return page("Working log · Proofs in the Wild", "skills/working-log.html", skill_band("working-log"),
                body, depth=1, description=SKILL_BLURB["working-log"])


# ---------------------------------------------------------------- How we test

STATUS_LABEL = {"on_page": "On the page", "missed": "Missed", "chat_only": "Said in chat only",
                "mentioned": "Mentioned, not listed"}
GRADED = ("design-review", "pr-qa")


def code_spans(text):
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", esc(text))


def misses(root):
    """Every scored flaw that at least one graded skill did not put on its page, run by run.

    Returns (rows, whats): rows are (stack, run_id, flaw_id, {skill: status}); whats maps
    (stack, flaw_id) to the flaw's description from <stack>/flaws.json."""
    rows, whats = [], {}
    for sp in sorted(glob.glob(os.path.join(root, "*", "runs", "*", "score.json"))):
        try:
            with open(sp, encoding="utf-8") as f:
                score = json.load(f)
        except (OSError, ValueError):
            continue
        stack = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(sp))))
        fp = os.path.join(root, stack, "flaws.json")
        if os.path.isfile(fp):
            with open(fp, encoding="utf-8") as f:
                for fl in json.load(f).get("flaws", []):
                    whats[(stack, fl["id"])] = fl.get("what", "")
        run_id = os.path.basename(os.path.dirname(sp))
        for fl in score.get("flaws", []):
            st = {k: (v.get("status") if isinstance(v, dict) else None) for k, v in fl.get("skills", {}).items()}
            if any(st.get(k) and st.get(k) != "on_page" for k in GRADED):
                rows.append((stack, run_id, fl["id"], st))
    return rows, whats


def misses_html(root):
    rows, whats = misses(root)
    if not rows:
        return "<p>None so far.</p>"
    seen = []
    for stack, _, fid, _ in rows:
        if (stack, fid) not in seen:
            seen.append((stack, fid))
    flaws = "".join("<li><b>%s</b> (%s): %s</li>" % (esc(fid), esc(stack_name(stack)),
                                                    code_spans(whats.get((stack, fid), ""))) for stack, fid in seen)

    def cell(v):
        return '<td class="%s">%s</td>' % ("ok" if v == "on_page" else "no", esc(STATUS_LABEL.get(v, v or "not run")))
    trs = "".join("<tr><td>%s</td><td>%s</td><td>%s</td>%s</tr>" % (
        esc(stack_name(stack)), esc(run_label(run)), esc(fid), "".join(cell(st.get(k)) for k in GRADED))
        for stack, run, fid, st in rows)
    return ("<p>The flaws:</p><ul>%s</ul><div class=\"tablewrap\"><table><tr><th>Stack</th><th>Run</th>"
            "<th>Flaw</th><th>Design review</th><th>PR QA</th></tr>%s</table></div>" % (flaws, trs))


def how_we_test_page(ctx, n, rows):
    trs = "".join(
        "<tr><td>%s</td><td>%s</td><td>%s</td><td class=\"%s\">%s</td><td>%s</td><td>%s</td></tr>" % (
            esc(r["run_id"]), esc(stack_name(r["stack"])), esc(r["proofs"]), "ok" if r["completed"] else "no",
            "completed" if r["completed"] else "did not complete", esc(r["detection"]),
            '<a href="%s">the change</a>' % esc(r["pr"]) if r["pr"] else "none")
        for r in rows)
    body = (
        '<div class="in prose">'
        "<h2>How a run works</h2><p>Each run starts from a small demo app on one stack. A fresh Claude Code "
        "session installs Proofs, asks for a working log and a design review of the app's main page, works "
        "the review to completion, opens a pull request, and runs PR QA. The outcome of each skill, the "
        "versions used and a report that links the evidence are committed with the run.</p>"
        "<h2>How runs are graded</h2><p>From Astro run 3 on, a run gets two grades.</p><ul>"
        "<li><b>Completion</b>: every skill finished with no help from the developer, no hung turn, and "
        "within the run's budget.</li><li><b>Detection</b>: did the skills find the flaws known to be in the "
        "app? <code>bin/score-run</code> grades this from the run's committed files, with keywords and simple "
        "matching rules, no model.</li></ul>"
        "<p>A stack's known flaws are in <code>&lt;stack&gt;/flaws.json</code>: what the flaw is, the "
        "viewports where it shows, the source files it lives in, and the words that name it. For each flaw "
        "and each of design review and PR QA, the result is one of:</p><ul>"
        "<li><b>On the page</b>: the skill's committed page lists the flaw as something the developer decides "
        "on (a design review item, or a PR QA finding).</li>"
        "<li><b>Mentioned</b>: the page names the flaw, but only in an intro or a note, not as an item. It "
        "does not count toward the pass rule.</li>"
        "<li><b>Chat only</b>: the page does not name it, but the session said it in chat. A developer who "
        "reads only the pages never sees it.</li><li><b>Missed</b>: neither.</li></ul>"
        "<p>A run passes detection when at least 2 of every 3 flaws are on a page and no page calls the work "
        "clean while it is not. It passes overall only if both grades pass.</p>"
        "<p><b>Pre-registered or post-hoc.</b> A flaw written down before the run is pre-registered. A flaw "
        "found by reading a run's evidence afterward is post-hoc and labeled that way. Stacks with no "
        "<code>flaws.json</code> have a completion grade only.</p>"
        "<p><b>Matchers are frozen before a run.</b> A flaw's keywords change only before a run, never after "
        "reading that run's output; any later change is dated in its <code>changes</code> list and the run "
        "is marked rescored.</p>"
        "<p><b>Known limits.</b> The flaws so far were planted or chosen by Claude, the same model family "
        "that runs the skills, so they may be the kind Claude finds easily. Keywords miss a flaw described "
        "in words nobody listed.</p>"
        '<h2 id="stacks">Stacks: %d</h2><p>A stack counts once it has a run in which every skill passed. '
        "Each stack is a different web framework.</p>"
        '<h2 id="problems">Problems caught: %d</h2><p>Each problem counts once, however many runs or skills '
        "reported it, and only after a person approved it for this site. Each one is on its skill's page "
        "with the words Proofs wrote and a link to the page it wrote them on.</p>"
        '<h2 id="runs">Runs: %d</h2><p>Every run folder in the repository, whether or not it completed.</p>'
        '<div class="tablewrap"><table><tr><th>Run</th><th>Stack</th><th>Proofs</th><th>Result</th>'
        "<th>Detection</th><th>Change</th></tr>%s</table></div>"
        '<h2 id="missed">What Proofs missed</h2><p>Every known flaw in a scored run that a skill did not put '
        "on its page, with what the other skill did. Runs with no known flaws are not scored, so they "
        "cannot appear here.</p>%s</div>" % (n["stacks"], n["problems"], n["runs"], trs, misses_html(ctx.root)))
    band = ('<div class="phd"><h1>How we test</h1><p class="lede">Every number traces to a run: how a run '
            'works, how it is graded, every run in one table, and what Proofs missed.</p></div>')
    return page("How we test · Proofs in the Wild", "how-we-test.html", band, body,
                description="How Proofs in the Wild runs and grades every test, with every run and every miss.")


# ---------------------------------------------------------------- README

def counts_block(n):
    """The README's three numbers, each linked to the table on How we test that adds it up."""
    return ("<!-- counts:start -->\n"
            "[**%d** stacks tested](%s/how-we-test.html#stacks) · "
            "[**%d** problems caught](%s/how-we-test.html#problems) · "
            "[**%d** runs](%s/how-we-test.html#runs)\n"
            "<!-- counts:end -->" % (n["stacks"], SITE, n["problems"], SITE, n["runs"], SITE))


def badges_block(n):
    wild = "%d_problems_caught_%%C2%%B7_%d_runs" % (n["problems"], n["runs"])
    return (
        "<!-- badges:start -->\n"
        '  <img src="https://img.shields.io/badge/Claude_Code-plugin-c2410c" alt="Claude Code plugin">\n'
        '  <img src="https://img.shields.io/badge/skills-13-1d1b17" alt="13 skills">\n'
        '  <img src="https://img.shields.io/badge/stacks_tested-%d-1d1b17" alt="%d stacks tested">\n'
        '  <img src="https://img.shields.io/badge/license-MIT-6b6458" alt="MIT license">\n'
        '  <a href="%s/how-we-test.html"><img src="https://img.shields.io/badge/in_the_wild-%s-2f6b3a" '
        'alt="In the wild: %d problems caught across %d runs"></a>\n'
        "  <!-- badges:end -->" % (n["stacks"], n["stacks"], SITE, wild, n["problems"], n["runs"]))


def rewrite_readme(text, n):
    text = re.sub(r"<!-- counts:start -->.*?<!-- counts:end -->", lambda m: counts_block(n), text, flags=re.S)
    text = re.sub(r"<!-- badges:start -->.*?<!-- badges:end -->", lambda m: badges_block(n), text, flags=re.S)
    return text


# ---------------------------------------------------------------- Build

def render(root):
    catches = cat.load(os.path.join(root, "site-src", "catches.json"))
    approved = [c for c in catches if c.get("approved") is True]
    n = cat.counts(catches, root)
    ctx = Ctx(root, approved)
    with open(os.path.join(HERE, "site.css"), encoding="utf-8") as f:
        css = f.read()
    with open(os.path.join(HERE, "site.js"), encoding="utf-8") as f:
        js = f.read()
    files = {
        "index.html": index_page(ctx, n),
        "how-we-test.html": how_we_test_page(ctx, n, cat.runs_table(root)),
        "site.css": css,
        "site.js": js,
    }
    for skill in SKILL_TITLE:
        files["skills/%s.html" % skill] = (working_log_page(ctx) if skill == "working-log"
                                          else skill_page(ctx, skill))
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
    readme_path = os.path.join(root, "README.md")
    readme = None
    if os.path.isfile(readme_path):
        with open(readme_path, encoding="utf-8") as f:
            old = f.read()
        new = rewrite_readme(old, n)
        if new != old:
            readme = new
    bad = ["docs/%s: private pattern %r" % (name, hit)
           for name, text in files.items() for hit in privacy.scan_text(text)]
    if readme is not None:
        bad += ["README.md: private pattern %r" % hit for hit in privacy.scan_text(readme)]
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
    if readme is not None:
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(readme)
    print("stacks %d, problems %d, runs %d" % (n["stacks"], n["problems"], n["runs"]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
