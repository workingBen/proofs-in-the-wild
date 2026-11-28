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


def item_html(c):
    stack = STACK_NAMES.get(c["stack"], c["stack"])
    link = REPO_BLOB + c["page"]
    parts = [
        "<p><b>%s</b></p>" % _esc(c["problem"]),
        "<blockquote>%s</blockquote>" % _esc(c["quote"]),
        "<p class=\"meta\">%s<br>Stack: %s. Run: %s. Proofs version: %s.<br>"
        "<a href=\"%s\">The page on GitHub</a></p>" % (
            _esc(KIND_WORDS.get(c["kind"], c["kind"])), _esc(stack), _esc(c["run_id"]),
            _esc(c.get("proofs") or "not recorded"), _esc(link)),
    ]
    if c.get("note"):
        parts.append("<p class=\"note\"><b>Note:</b> %s</p>" % _esc(c["note"]))
    return "".join(parts)


def build_spec(catches):
    sections = []
    for skill in ("design-review", "pr-qa"):
        mine = [c for c in catches if c["skill"] == skill]
        if not mine:
            continue
        items = []
        for c in mine:
            items.append({
                "id": c["id"],
                "label": c["problem"],
                "category": STACK_NAMES.get(c["stack"], c["stack"]),
                "location": c["run_id"],
                "body_html": item_html(c),
            })
        sections.append({"id": skill, "kind": "review", "title": SKILL_TITLES[skill],
                         "items": items})
    return {
        "mode": "review",
        "title": "Proofs in the Wild: catches to approve",
        "heading": "Which catches go on the site",
        "intro_html": INTRO,
        "project": {"name": "Proofs in the Wild", "session": SESSION,
                    "repo": "workingBen/proofs-in-the-wild"},
        "skill": "",
        "decisions": {"preset": "copy-edit", "buttons": BUTTONS},
        "css": "blockquote{margin:8px 0;padding:6px 12px;border-left:3px solid #8a8a8a;}"
               ".meta{font-size:14px;}.note{padding:6px 10px;background:rgba(200,150,0,.15);border-radius:4px;}",
        "sections": sections,
    }


def main(argv):
    if len(argv) != 3:
        print("usage: review_catches.py CATCHES OUT_SPEC", file=sys.stderr)
        return 2
    with open(argv[1], encoding="utf-8") as f:
        catches = json.load(f)
    os.makedirs(os.path.dirname(os.path.abspath(argv[2])), exist_ok=True)
    with open(argv[2], "w", encoding="utf-8") as f:
        json.dump(build_spec(catches), f, indent=2, ensure_ascii=False)
        f.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
