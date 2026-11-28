"""Private patterns from the 2026-11-27 pre-publication audit.

Anything the audit listed as a laptop detail, a personal address or an internal
link must never reach a public page. Patterns that name a person or a home
layout are assembled from pieces so this file does not hold the literal.
"""
import re

_AT = "@"
_DOT = r"\."

PATTERNS = [
    r"/Users/",
    r"/home/",
    r"claude\.ai/code/session_",
    r"file://",
    # owner's personal email local part (audit M3), and the bare OWNER_EMAIL hint
    "benjamin" + _DOT + "pellow",
    "ben" + _AT,
    # laptop folder layout (audit L1)
    "Local" + "_Documents/Code",
    "__agent" + "-projects",
    r"agent-projects/piw-",
    # scratchpad and uid paths (audit L2, L4)
    "claude" + "-501",
    r"-private-tmp-",
    r"/private/(?:tmp|var/folders)",
    # LAN IP (audit L3)
    "192" + _DOT + "168" + _DOT,
    # token-file convention (audit L4)
    _DOT + "piw-token",
    _DOT + "piw-private-terms",
    # scrub marker left by the earlier rewrite (audit L5)
    r"\[redacted\]",
    # session id, a bare UUID after "session"
    r"session_[0-9A-Za-z]{20,}",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in PATTERNS]


def scan_text(text):
    """Return every matched string (one entry per hit) for the private patterns."""
    hits = []
    for rx in _COMPILED:
        hits.extend(m.group(0) for m in rx.finditer(text or ""))
    return hits
