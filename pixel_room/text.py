"""Make text from outside safe to put in the SVG."""

import re
import unicodedata
from xml.sax.saxutils import escape as _escape

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")


# More than two combining marks in a row would spill over neighbouring lines.
STACKED = re.compile(r"([\u0300-\u036f\u0483-\u0489\u1ab0-\u1aff\u1dc0-\u1dff\u20d0-\u20ff]{2})"
                     r"[\u0300-\u036f\u0483-\u0489\u1ab0-\u1aff\u1dc0-\u1dff\u20d0-\u20ff]+")


def clean(value):
    """First line only, without control characters or e-mail addresses."""
    line = next((s for s in str(value).splitlines() if s.strip()), "")
    line = "".join(
        " " if c.isspace() else c
        for c in line
        # Cc/Cf/Cs/Co/Cn: control, bidi overrides, surrogates, unassigned.
        if c.isspace() or not unicodedata.category(c).startswith("C")
    )
    line = STACKED.sub(r"\1", line)
    return EMAIL.sub("[email]", " ".join(line.split()))


def cells(char):
    """Width in monospace cells: CJK and emoji take two, combining marks none."""
    if unicodedata.category(char) in ("Mn", "Me"):
        return 0
    return 2 if unicodedata.east_asian_width(char) in "WF" else 1


def width(value):
    return sum(map(cells, value))


def fit(value, limit):
    """Clean the text and shorten it to at most `limit` cells."""
    value = clean(value)
    if width(value) <= limit:
        return value
    kept, used = [], 0
    for char in value:
        used += cells(char)
        if used > limit - 1:
            break
        kept.append(char)
    return "".join(kept).rstrip() + "…"


def escape(value):
    return _escape(value, {'"': "&quot;", "'": "&apos;"})
