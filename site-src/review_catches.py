#!/usr/bin/env python3
"""Build a Proofs review-page spec from catches.json, one item per catch.

    python3 site-src/review_catches.py site-src/catches.json OUT_SPEC.json

The owner approves, denies or asks for a reworded catch. Stdlib only.
"""
import html
import json
import os
import sys

REPO_BLOB = "https://github.com/workingBen/proofs-in-the-wild/blob/main/"
SESSION = "GL - Proofs in the Wild 2"
SKILL_TITLES = {
    "design-review": "design-review: problems named before a change",
    "pr-qa": "pr-qa: problems named in a pull request check",
}
KIND_WORDS = {
    "planted": "Planted: a flaw put into the app before the run, which the skill found",
    "found-after": "Found after: a problem listed after the run was graded",
    "found-in-app": "Found in the app: a real problem nobody planted",
}
STACK_NAMES = {"nextjs": "Next.js", "sveltekit": "SvelteKit", "react-router": "React Router",
               "django": "Django", "rails": "Rails", "vue": "Vue", "astro": "Astro",
               "angular": "Angular"}

INTRO = (
    "<p>Every catch below is something a Proofs skill named on its own page in a real run. "
    "Visitors to the site will see only the ones you approve.</p>"
    "<p><b>Approve</b> what is real and fairly worded. <b>Deny</b> what is not a catch. "
    "<b>Revise</b> with a note when the wording needs to change; I will reword it and "
    "show it again. Items with a <b>Note</b> carry my reason for doubt or my recommendation.</p>"
)

BUTTONS = [
    {"state": "accept", "label": "✓ Approve", "export": "ACCEPT", "comment": "optional"},
    {"state": "deny", "label": "✕ Deny", "export": "DENY", "comment": "optional"},
    {"state": "revise", "label": "↻ Revise", "export": "REVISE", "comment": "required"},
]


def _esc(text):
    return html.escape(text or "", quote=True)


def _img(name, alt):
    return "<img src=\"{{asset:%s}}\" alt=\"%s\">" % (name, _esc(alt))


def image_html(images):
    """The two picture blocks, from asset names: card, before, after (each optional)."""
    out = []
    if images.get("card"):
        out.append("<p class=\"lbl\"><b>What Proofs showed</b></p><div class=\"cardshot\">%s</div>"
                   % _img(images["card"], "The part of the Proofs page that names the problem"))
    if images.get("before") and images.get("after"):
        out.append(
            "<p class=\"lbl\"><b>The app</b></p><div class=\"ba\">"
            "<div><p class=\"cap\">Before</p><div class=\"scrollbox\">%s</div></div>"
            "<div><p class=\"cap\">After</p><div class=\"scrollbox\">%s</div></div></div>"
            % (_img(images["before"], "The app before the change"),
               _img(images["after"], "The app after the change")))
    return "".join(out)


def item_html(c, images=None):
    stack = STACK_NAMES.get(c["stack"], c["stack"])
    link = REPO_BLOB + c["page"]
    parts = [
        "<p><b>%s</b></p>" % _esc(c["problem"]),
        image_html(images or {}),
        "<blockquote>%s</blockquote>" % _esc(c["quote"]),
        "<p class=\"meta\">%s<br>Stack: %s. Run: %s. Proofs version: %s.<br>"
        "<a href=\"%s\">The page on GitHub</a></p>" % (
            _esc(KIND_WORDS.get(c["kind"], c["kind"])), _esc(stack), _esc(c["run_id"]),
            _esc(c.get("proofs") or "not recorded"), _esc(link)),
    ]
    if c.get("note"):
        parts.append("<p class=\"note\"><b>Note:</b> %s</p>" % _esc(c["note"]))
    return "".join(parts)


def shot_names(c):
    """File names the card_shots.cjs script writes for this catch."""
    vp = 390 if 390 in (c.get("viewports") or []) else 1440
    return {"card": "%s-card.jpg" % c["id"],
            "before": "%s-%d-before.jpg" % (c["run_id"], vp),
            "after": "%s-%d-after.jpg" % (c["run_id"], vp)}


def build_spec(catches, shots_dir=None, spec_dir=None, only=None):
    """With shots_dir, each item shows its pictures; the files found there become assets,
    as paths relative to spec_dir (the builder reads them, so their bytes stay out of the spec)."""
    assets = {}
    sections = []
    for skill in ("design-review", "pr-qa"):
        mine = [c for c in catches if c["skill"] == skill]
        if not mine or (only and skill != only):
            continue
        items = []
        for c in mine:
            images = {}
            if shots_dir:
                for key, fname in shot_names(c).items():
                    full = os.path.join(shots_dir, fname)
                    if os.path.isfile(full):
                        images[key] = fname
                        assets[fname] = os.path.relpath(full, spec_dir or ".")
            items.append({
                "id": c["id"],
                "label": c["problem"],
                "category": STACK_NAMES.get(c["stack"], c["stack"]),
                "location": c["run_id"],
                "body_html": item_html(c, images),
            })
        sections.append({"id": skill, "kind": "review", "title": SKILL_TITLES[skill],
                         "items": items})
    spec = {
        "mode": "review",
        "title": "Proofs in the Wild: catches to approve",
        "heading": "Which catches go on the site",
        "intro_html": INTRO,
        "project": {"name": "Proofs in the Wild", "session": SESSION,
                    "repo": "workingBen/proofs-in-the-wild"},
        "skill": "",
        "decisions": {"preset": "copy-edit", "buttons": BUTTONS},
        "css": "blockquote{margin:8px 0;padding:6px 12px;border-left:3px solid #8a8a8a;}"
               ".lbl{margin:14px 0 4px;}.cap{margin:0 0 4px;font-size:14px;font-weight:600;}"
               ".cardshot img,.scrollbox img{display:block;width:100%;height:auto;}"
               ".cardshot{border:1px solid #8a8a8a;border-radius:4px;overflow:hidden;}"
               ".ba{display:grid;grid-template-columns:1fr 1fr;gap:12px;align-items:start;}"
               ".scrollbox{height:520px;overflow:auto;border:1px solid #8a8a8a;border-radius:4px;}"
               "@media(max-width:700px){.ba{grid-template-columns:1fr;}}"
               ".meta{font-size:14px;}.note{padding:6px 10px;background:rgba(200,150,0,.15);border-radius:4px;}",
        "sections": sections,
    }
    if assets:
        spec["assets"] = assets
    return spec


def main(argv):
    args = argv[1:]
    shots = only = None
    while "--shots" in args:
        i = args.index("--shots")
        shots = args[i + 1]
        del args[i:i + 2]
    while "--only" in args:
        i = args.index("--only")
        only = args[i + 1]
        del args[i:i + 2]
    if len(args) != 2:
        print("usage: review_catches.py CATCHES OUT_SPEC [--shots DIR] [--only SKILL]", file=sys.stderr)
        return 2
    with open(args[0], encoding="utf-8") as f:
        catches = json.load(f)
    out = os.path.abspath(args[1])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    spec = build_spec(catches, shots_dir=os.path.abspath(shots) if shots else None,
                      spec_dir=os.path.dirname(out), only=only)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=2, ensure_ascii=False)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
