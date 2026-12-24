"""Shared normalization for text comparison (verification contract §Normalization).

Two allowlists:
- PRODUCTION: what v2 output is allowed to differ from the source by (A1-A5).
- CALIBRATION adds v1's known, accepted divergences (quote folding) so that
  calibrating against v1 markdown doesn't drown in them. v2 generation must NOT
  rely on the calibration extras.
"""

import re
import unicodedata

LIGATURES = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "ﬅ": "ft", "ﬆ": "st"}
INVISIBLES = re.compile("[­​‌‍⁠﻿\u200e\u200f]")  # soft hyphen, zero-widths, bidi marks (fable-5-2 p.259 'None\u200e')
# A hyphenated compound that wraps after its hyphen extracts as 'X- y'
# ('introspection- based', 'Self- knowledge'); the faithful render joins it to
# 'X-y'. Fold both forms to 'X-y' so the comparison is wrap-insensitive (an A2
# sibling — text-form-only, never affects output). Whitespace-run tolerant:
# page_body_text puts two spaces at a wrap.
WRAP_HYPHEN = re.compile(r"(\w)-\s+(?=[a-z])")

# v1 stored straight quotes (renderer smart-quoted them); fold for calibration only.
CALIBRATION_FOLDS = {
    "“": '"', "”": '"',          # curly double quotes
    "‘": "'", "’": "'",          # curly single quotes
    "‑": "-",                     # non-breaking hyphen
}


def normalize(text: str, calibration: bool = False) -> str:
    text = unicodedata.normalize("NFC", text)
    for k, v in LIGATURES.items():
        text = text.replace(k, v)
    text = INVISIBLES.sub("", text)
    text = WRAP_HYPHEN.sub(r"\1-", text)
    if calibration:
        for k, v in CALIBRATION_FOLDS.items():
            text = text.replace(k, v)
    return text


# ☐: a checkbox the PDF draws as a shape (claude-opus-4-7 p.31)
BULLET_GLYPHS = "●•◦▪‣○■□☐"  # ■/□: third-level bullets (opus-5 p.83, fable-5.1 p.42) — mirrors assemble.BULLETS

# End-of-line hyphenation join (A1), the OUTPUT-side transform shared by the
# serializer and the oracle's body-text projection so T1 sees both sides
# identically. 'informa- tion' → 'information'; suspended compounds keep
# their hyphen via the and/or/to lookahead ('single- and multi-'); and a
# wrap INSIDE a suspended-compound family keeps the hyphen too ('single- and
# multi- | turn' joins to 'multi-turn', not 'multiturn').
A1_HYPHEN = re.compile(r"(\w)- (?!(?:and|or|to)\b)(?=[a-z])")

# Only a LINE END is a wrap. A hyphen-space INSIDE one span is the
# publisher's own text ('no-chain-of- thought', fable-5-2 p.44; 'Opus- and
# Sonnet- class models', risk-report p.181, whose wrap falls after 'and'):
# both T1 sides swap that space for a same-length guard before the lines are
# joined, so A1 never sees it, and join_wrap_hyphens restores it.
INLINE_HYPHEN_GUARD = ""
_INLINE_HYPHEN = re.compile(r"(\w)- (?=[a-z])")


def guard_inline_hyphens(text: str) -> str:
    return _INLINE_HYPHEN.sub(lambda m: m.group(1) + "-" + INLINE_HYPHEN_GUARD, text)


def join_wrap_hyphens(text: str) -> str:
    def _sub(m):
        if re.search(rf"\w-[ {INLINE_HYPHEN_GUARD}](?:and|or|to)\b",
                     text[max(0, m.start() - 40):m.start()]):
            return m.group(1) + "-"
        return m.group(1)
    return A1_HYPHEN.sub(_sub, text).replace(INLINE_HYPHEN_GUARD, " ")


# MIRROR of A1 — the line wraps BEFORE the hyphen, so the continuation opens
# with it ('national-security' | '-relevant'). Unlike A1 this is NOT safe as
# a text rule: 'sed -i' and 'well-resourced and -staffed' are identical in
# text and must keep their space. It is therefore applied only where the
# LINE BOUNDARY is known — the join sites in oracle.page_body_text and
# assemble.block_text_and_marks, via this predicate.
LEAD_HYPHEN = re.compile(r"^-[a-z]", re.I)
# a digit raised on a lone Greek letter is a power, part of a name ('τ²-bench',
# claude-opus-4-6 p.21), never a footnote mark
POWER_BASE = re.compile(r"(?<![^\W\d_])[\u0370-\u03ff][\s\u200b]*$")
OPEN_WORD = re.compile(r"[A-Za-z][-/]$")         # …then U+200B, as pdftext marks it
OPEN_COMPOUND = re.compile(r"[A-Za-z]-\u200b$")
OPEN_PATH = re.compile(r"[A-Za-z]/\u200b$")
COMPOUND_REST = re.compile(r"(?!(?:and|or|to)\b)[A-Za-z]")


def open_compound(prev_line: str, next_line: str) -> bool:
    """The line break falls after a compound's hyphen or inside a path."""
    head = next_line.lstrip()
    return bool(prev_line and (OPEN_COMPOUND.search(prev_line) and COMPOUND_REST.match(head)
                               or OPEN_PATH.search(prev_line) and re.match(r"[\[A-Za-z]", head)))


def wrap_joins_tight(prev_line: str, next_line: str) -> bool:
    """True when a line join must NOT insert a space: the continuation opens
    with a hyphen that belongs to the word the previous line ended on, or the
    previous line ends in a compound's own hyphen ('evaluation-' |
    'awareness', claude-opus-4-7 p.94), which only a browser's print tells
    from a hyphenated word (pdftext)."""
    if open_compound(prev_line, next_line):
        return True
    return bool(prev_line and prev_line.rstrip()[-1:].isalnum()
                and LEAD_HYPHEN.match(next_line.lstrip()))


# a word too long for its line: Google Docs cuts it before its last letter
# ('reasoning-independen' | 't commitment', opus-4-8 p.191). A line that ends
# between words keeps its trailing space, so its absence is the signal; 'a' is
# a word of its own.
_CUT_TAIL = re.compile(r"[b-z] ")


def cuts_word(prev_line: str, next_line: str) -> bool:
    """True when the line break falls inside a word, before its last letter."""
    return bool(prev_line and prev_line[-1].isalpha() and prev_line[-1].islower()
                and _CUT_TAIL.match(next_line))

# Google Docs exports mark list markers with a zero-width space after the
# glyph/number ("●​Text", "1.​Text") — the shared mechanical signature used by
# both the generator (assemble) and the ST structural invariant.
import re as _re
LIST_MARKER = _re.compile(r"^([●•◦▪‣○■□-]|\d{1,2}[.)]|[a-z][.)]|(?:ii|iii|iv|vi{1,3}|ix|xi{1,3})[.)])​")  # incl. lettered (a. b. c.) and roman (ii. iii.) sub-lists and hyphen bullets; mirrors assemble.LIST_MARKER


def squash(text: str, calibration: bool = False) -> str:
    """Space-free token-normalized key — immune to span-join glue, wrapping,
    and bullet glyphs. Production-safe by default; callers that deliberately
    isolate structure from already-gated glyph differences must opt in to the
    historical calibration folds explicitly."""
    return "".join(tokens(text, calibration))


def tokens(text: str, calibration: bool = False) -> list[str]:
    """Whitespace-insensitive token stream (A2). Bullet glyphs are layout
    artifacts (list structure is checked by ST invariants), dropped (A5) —
    including when glued to the following word. Python's Unicode-aware split
    makes NBSP an ordinary A2 whitespace run in production; it is not a hidden
    calibration-only character fold."""
    out = []
    for t in normalize(text, calibration).split():
        t = t.lstrip(BULLET_GLYPHS)
        if t:
            out.append(t)
    return out
