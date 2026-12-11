"""takes.py: reading the committed takes that the pages of results/0.0.1 are made of: the summary page of a quick-set A/B take
(quick.md, the committed form of a take whose raw runs are not) and the summaries of tools/bench/chain.py. Nothing is measured."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "tools/bench", ROOT / "tools", ROOT / "tools/collect", Path(__file__).resolve().parent):
    sys.path.insert(0, str(_p))
import builds  # noqa: E402
import optimizations  # noqa: E402

CUMULATIVE = ROOT / "results/cumulative"
QUICK = CUMULATIVE / "quick-set"


class Quick:
    """One quick-set A/B page: `rows[(point, metric)]` = {"a", "b", "delta" (percent), "judgement"}."""

    def __init__(self, name, before):
        """`before`: the build of tools/builds.toml its side A must be; side B must be `optimized`."""
        self.path = QUICK / name / "quick.md"
        text = self.path.read_text()
        self.sides = {s: (m, b) for s, m, b in re.findall(r"^([AB]): mdp=([0-9a-f]+) bench=([0-9a-f]+)", text, re.M)}
        for side, build in (("A", before), ("B", "optimized")):
            entry = builds.recorded_builds()[build]
            mdp, bench = self.sides[side]
            if not entry["mdp"].startswith(mdp) or not entry.get("taken_as", entry["bench"]).startswith(bench):
                raise ValueError("%s: side %s is not the build `%s` of tools/builds.toml" % (self.path, side, build))
        table = text.split("## Every point and metric", 1)[1].split("\n## ", 1)[0]
        self.rows, self.points = {}, []
        for line in table.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 8 or cells[0] in ("point", "---"):
                continue
            point, metric = cells[0], cells[1]
            if point not in self.points:
                self.points.append(point)
            self.rows[(point, metric)] = {"a": float(cells[2]), "b": float(cells[3]), "delta": float(cells[4].rstrip(" %")), "judgement": cells[7]}
        left = text.split("## Runs left out", 1)
        self.left_out = [[c.strip() for c in l.strip().strip("|").split("|")] for l in left[1].splitlines() if l.startswith("|")][2:] if len(left) == 2 else []

    def rate(self, point):
        return self.rows.get((point, "messages_per_s")) or self.rows[(point, "payload_gbytes_per_s")]


def chain(name):
    """The summary results/cumulative/NAME.json as an optimizations.Take."""
    source = {"takes": {name: "results/cumulative/%s.json" % name}}
    return optimizations.load_takes(source)[name]


def amount(v):
    """A rate or a count: 42 867, 1.24 M."""
    if v is None:
        return "-"
    if v >= 1e6:
        return "%.2f M" % (v / 1e6)
    if v >= 1000:
        return "{:,.0f}".format(v).replace(",", " ")
    return "%.0f" % v if v >= 100 else "%.3g" % v


def change(before, after):
    """`x4.1` from four times up, else a percentage."""
    r = after / before
    if r >= 3:
        return "x%.0f" % r if r >= 10 else "x%.1f" % r
    return "%+.0f %%" % (100 * (r - 1))


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"] + ["| " + " | ".join(r) + " |" for r in rows] + [""]
