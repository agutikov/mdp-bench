#!/usr/bin/env python3
"""performance_check.py: the figures of the library's docs/performance.md are figures of results/0.0.1.

    tools/results/performance_check.py --check

The library's page summarises the record of version 0.0.1 and is written by hand. This holds every figure of its tables to one of
the record's pages: the same number, or one the record writes shorter ("891 571" there is "891.6 k"). It does not hold which row a figure is of.
Writes nothing.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import mdp_tree  # noqa: E402

RECORD = ("results/0.0.1/README.md", "results/0.0.1/comparison.md")
NUMBER = re.compile(r"(?<![\w.])(\d{1,3}(?: \d{3})+|\d+(?:\.\d+)?)( ?[Mk](?![\w]))?")
LABELS = ("Message", "Block size, messages open", "Requests open")  # columns that say what a row is of


def figures(text):
    """(value, how far a finer figure may be from it) of every number of `text`: half of the last digit for one written as "891.6 k", else nothing."""
    for digits, suffix in NUMBER.findall(text):
        digits = digits.replace(" ", "")
        scale = {"M": 1e6, "k": 1e3}.get(suffix.strip(), 1)
        decimals = len(digits.partition(".")[2])
        yield float(digits) * scale, 0.5 * 10 ** -decimals * scale if suffix and decimals else 0.0


def missing(page, record):
    """The table figures of `page` that no figure of `record` rounds to."""
    have = list(figures(record))
    out, head = [], None
    for line in page.splitlines():
        if not line.startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if head is None:
            head = cells
            continue
        for name, cell in zip(head, cells):
            if name in LABELS or set(cell) <= {"-"}:
                continue
            cell = re.sub(r"\(.*?\)", "", cell)
            for value, _ in figures(cell):
                if not any(abs(value - v) <= rounding + value * 1e-9 for v, rounding in have):
                    out.append("%s of %r" % (cell, line))
    return out


def main(argv):
    if argv != ["--check"]:
        print(__doc__, file=sys.stderr)
        return 2
    page = Path(mdp_tree.require_source()) / "docs" / "performance.md"
    bad = missing(page.read_text(), "\n".join((ROOT / p).read_text() for p in RECORD))
    for b in bad:
        print("performance_check: not in the record of 0.0.1: %s" % b, file=sys.stderr)
    if not bad:
        print("performance_check: ok")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
