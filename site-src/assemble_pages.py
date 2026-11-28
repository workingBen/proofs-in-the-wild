#!/usr/bin/env python3
"""Assemble the GitHub Pages site into a directory (default _site/). Stdlib only.

_site/ = a copy of docs/ (minus docs/superpowers/) + every evidence page the site links,
copied to _site/view/<same repo path>, + .nojekyll. Run by .github/workflows/pages.yml;
run it locally to see exactly what would be published.

  python3 site-src/assemble_pages.py [--root .] [--out _site]
"""
import os
import re
import shutil
import sys
import urllib.parse

EV_LINK = re.compile(r'href="(?:\.\./)*view/([^"#]+)"')


def evidence_paths(docs):
    found = set()
    for d, dirs, names in os.walk(docs):
        dirs[:] = [x for x in dirs if x != "superpowers"]
        for n in names:
            if n.endswith(".html"):
                with open(os.path.join(d, n), encoding="utf-8") as f:
                    found.update(urllib.parse.unquote(m) for m in EV_LINK.findall(f.read()))
    return sorted(found)


def main(argv):
    args = argv[1:]
    root, out = ".", "_site"
    while args:
        flag = args.pop(0)
        if flag == "--root":
            root = args.pop(0)
        elif flag == "--out":
            out = args.pop(0)
        else:
            sys.stderr.write("unknown argument: %s\n" % flag)
            return 2
    root = os.path.abspath(root)
    docs = os.path.join(root, "docs")
    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(docs, out, ignore=shutil.ignore_patterns("superpowers"))
    paths = evidence_paths(docs)
    for rel in paths:
        src = os.path.join(root, rel)
        if not os.path.isfile(src):
            sys.stderr.write("linked evidence page is missing: %s\n" % rel)
            return 1
        dest = os.path.join(out, "view", rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copyfile(src, dest)
    open(os.path.join(out, ".nojekyll"), "w").close()
    print("assembled %s: docs/ + %d evidence pages" % (out, len(paths)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
