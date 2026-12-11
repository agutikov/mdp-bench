#!/usr/bin/env python3
"""optimizations.py: results/0.0.1/optimizations.md, every change of the data path that was considered, applied or not, with what
it did to the rates.

    tools/results/optimizations.py              rewrites the page
    tools/results/optimizations.py --check      fails when the page is not what the sources give, or the sources do not hold up (below)
    tools/results/optimizations.py --print      prints the page
    tools/results/optimizations.py --take [ARGS]  takes every take the sources name again (tools/bench/chain.py again, which builds
                                                each build of a take at its recorded commits and writes the summary back), then rewrites
                                                the page; ARGS go to chain.py (--rounds N). A measurement, never a test: on mains power,
                                                with nothing else running. A take with a build under [gone] cannot be taken again

Sources: optimizations.toml beside this file (the rows, written by hand) and the summaries of takes of tools/bench/chain.py that
it names (every number of the page is computed from them; no clock is read).

--check also fails on a row that names a build a take does not hold, on a build of the knockout take that no row reads, on a build
of the cumulative take without a description, and on a key of the library that the measured version does not have.
"""
import json
import re
import statistics
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE / "optimizations.toml"
PAGE = ROOT / "results/0.0.1/optimizations.md"
for _p in (ROOT / "tools/bench", ROOT / "tools", ROOT / "tools/collect"):
    sys.path.insert(0, str(_p))
from lib import aggregate as ag, noisebound, quickset  # noqa: E402
import builds  # noqa: E402
import mdp_tree  # noqa: E402

VERDICTS = ("applied", "rejected", "not built", "open")
KEY = re.compile(r"\bkeys? ((?:`[a-z0-9_]+`(?:, )?)+)")


class Take:
    """The runs of one summary of chain.py."""

    def __init__(self, path, thresholds, noise):
        with open(path, encoding="utf8") as f:
            self.doc = json.load(f)
        self.points = {p["id"]: p for p in self.doc["points"]}
        self.order = self.doc["order"]
        self.thresholds, self.noise = thresholds, noise
        self.runs = {}
        for r in self.doc["runs"]:
            if r["counted"]:
                self.runs.setdefault((r["side"], r["point"]), {})[r["round"]] = r

    def values(self, side, point, metric):
        return [r[metric] for r in self.runs.get((side, point), {}).values() if r.get(metric) is not None]

    def median(self, side, point, metric):
        v = self.values(side, point, metric)
        return statistics.median(v) if v else None

    def rate_metric(self, point):
        return ag.PRIMARY[self.points[point]["class"]]

    def compare(self, before, after, point, metric):
        """(percent of `after` over `before` by their medians, the judgement), or None when a side has no counted run. A change
        beyond its threshold counts only when every round the two builds share moved the same way: otherwise it reads as within."""
        a, b = self.median(before, point, metric), self.median(after, point, metric)
        if not a or b is None:
            return None
        delta = (b / a - 1) * 100
        threshold, _ = quickset.threshold_of(point, metric, self.points[point]["class"], self.thresholds, self.noise)
        verdict = quickset.judge(delta, metric, threshold).split(",")[0]
        first, second = self.runs[(before, point)], self.runs[(after, point)]
        ways = {(second[r][metric] > first[r][metric]) for r in first.keys() & second.keys()}
        return delta, verdict if len(ways) == 1 else "within"


def load_takes(source):
    thresholds = quickset.read_thresholds(quickset.THRESHOLDS)
    noise = noisebound.load(quickset.NOISE)
    return {name: Take(ROOT / path, thresholds, noise) for name, path in source["takes"].items() if (ROOT / path).exists()}


def percent(delta):
    return "x%.3g" % (1 + delta / 100) if delta >= 200 else "%+.0f %%" % delta


def effect(takes, pair):
    """The rates that moved beyond their thresholds from one build of a take to another, in words."""
    name, before, after = pair
    take = takes[name]
    better, worse, seen = [], [], 0
    for point in take.points:
        got = take.compare(before, after, point, take.rate_metric(point)) if "class" in take.points[point] else None
        if got is None:
            continue
        seen += 1
        if got[1] != "within":
            (better if got[1] == "better" else worse).append("`%s` %s" % (point, percent(got[0])))
    if not seen:
        return "no counted run"
    text = []
    if better:
        text.append("better: " + ", ".join(better))
    if worse:
        text.append("**worse**: " + ", ".join(worse))
    return "; ".join(text) if text else "no rate beyond its threshold (%d points)" % seen


def keys_of_version():
    """The keys of the library's configuration in the version measured."""
    source = mdp_tree.require_source()
    commit = builds.rev("optimized", "mdp")
    text = subprocess.run(["git", "-C", source, "show", commit + ":docs/config-keys.md"], capture_output=True, text=True, check=True).stdout
    return set(re.findall(r"^\| `([a-z0-9_]+)` \|", text, re.M))


def problems_of(source, takes, keys):
    out = []
    rows = source["row"]
    ids = [r["id"] for r in rows]
    out += ["row %s is listed twice" % i for i in sorted(set(ids)) if ids.count(i) > 1]
    out += ["take %s: %s does not exist" % (name, path) for name, path in source["takes"].items() if name not in takes]
    read = set()
    for r in rows:
        where = "row %s" % r["id"]
        if r["verdict"] not in VERDICTS:
            out.append("%s: verdict %r is none of %s" % (where, r["verdict"], ", ".join(VERDICTS)))
        if r["verdict"] != "applied" and not r.get("reason"):
            out.append("%s: a row that is not applied has a reason" % where)
        for group in KEY.findall(r.get("form", "")):
            out += ["%s: the library of the version has no key %s" % (where, k) for k in re.findall(r"`([a-z0-9_]+)`", group) if k not in keys]
        for key in ("step", "alone", "off"):
            pair = r.get(key)
            if isinstance(pair, list) and pair[0] in takes:
                out += ["%s: take %s holds no build %s" % (where, pair[0], side) for side in pair[1:] if side not in takes[pair[0]].order]
                read.update((pair[0], side) for side in pair[1:])
    if "knockout" in takes:
        out += ["no row reads the build %s of the knockout take" % s for s in takes["knockout"].order if ("knockout", s) not in read]
    if "line" in takes:
        out += ["[line] does not describe the build %s" % s for s in takes["line"].order if s not in source["line"]]
        out += ["[line] describes %s, which the take does not hold" % s for s in source["line"] if s not in takes["line"].order]
    return out


def amount(v):
    if v is None:
        return "-"
    if v >= 1e6:
        return "%.2f M" % (v / 1e6)
    if v >= 1e4:
        return "%.0f k" % (v / 1e3)
    if v >= 100:
        return "%.0f" % v
    return "%.2f" % v


def line_table(take, sides, metric_of, previous):
    """Rows of builds, columns of points: the median and, in brackets, the change from the build named for it, bold beyond a threshold."""
    points = [p for p in take.points if "class" in take.points[p]]
    lines = ["| build | " + " | ".join("`%s`" % p for p in points) + " |", "| --- |" + " --- |" * len(points)]
    for side in sides:
        cells = []
        for point in points:
            metric = metric_of(take, point)
            cell = amount(take.median(side, point, metric))
            before = previous.get(side)
            got = take.compare(before, side, point, metric) if before and metric != "rss_peak_bytes" else None
            if got is not None:
                cell += " (**%s**)" % percent(got[0]) if got[1] != "within" else " (%s)" % percent(got[0])
            cells.append(cell)
        lines.append("| `%s` | " % side + " | ".join(cells) + " |")
    return lines


def left_out(takes):
    lines = ["| take | build | point | round | why |", "| --- | --- | --- | --- | --- |"]
    n = 0
    for name, take in takes.items():
        for r in take.doc["runs"]:
            if not r["counted"]:
                n += 1
                lines.append("| %s | `%s` | `%s` | %s | %s |" % (name, r["side"], r["point"], r["round"], "; ".join(r.get("reasons", [])).replace("|", "/")[:300]))
    return lines if n else ["None."]


def page_of(source, takes):
    rows = source["row"]
    out = ["# The changes of the data path: applied, rejected, not built, open", "",
           "Generated by `tools/results/optimizations.py` from [optimizations.toml](../../tools/results/optimizations.toml) and the takes it "
           "names; `--check` holds the page. **Orientation only**: short windows of the quick set on one laptop over the loopback, medians of "
           "3 rounds (6 where the take says), judged by the thresholds of [`quick_thresholds.toml`](../../tools/bench/quick_thresholds.toml) "
           "where it has one and by the noise bound of the point's class where it has none ([quick-set.md](../../docs/quick-set.md)). A change "
           "counts, and in brackets is **bold**, when it is beyond its threshold and every round moved the same way. `bulk-1m` reads between "
           "0.8 and 1.8 GB/s from run to run on one build, so little at that point passes that rule. The quick set runs with both statistics "
           "histograms on, which are off by default and cost the sending side at 1 KiB ([the index](README.md)).", "",
           "## Every change considered", "", "| id | what | verdict | form and default |", "| --- | --- | --- | --- |"]
    out += ["| `%s` | %s | %s | %s |" % (r["id"], r["what"], r["verdict"], r.get("form", "-")) for r in rows]
    out += ["", "## What each does", "",
            "Rates that moved beyond their threshold. **Added**: from the build before it in the line of cumulative builds below (a step may hold "
            "several rows: they share it). **Alone**: on the unoptimized build. **On the final build**: for what is on by default, the final build "
            "over the same with it off or set back (better: it still pays); for a variant that is not the default, that variant over the final "
            "build.", "",
            "| id | added in the line | alone | on the final build | why not applied, and when to try again |", "| --- | --- | --- | --- | --- |"]
    for r in rows:
        cells = []
        for key in ("step", "alone", "off"):
            v = r.get(key)
            if isinstance(v, list):
                cells.append(effect(takes, v) if v[0] in takes else "not taken")
            else:
                cells.append(v or "-")
        why = " ".join(x for x in (r.get("reason"), "Again: " + r["retry"] if r.get("retry") else None) if x)
        out.append("| `%s` | %s | %s |" % (r["id"], " | ".join(cells), why or "-"))
    if "line" in takes:
        take = takes["line"]
        alone = [s for s in take.order if s.endswith("-alone")]
        line = [s for s in take.order if s not in alone]
        previous = dict(zip(line[1:], line[:-1]))
        previous.update({s: line[0] for s in alone})
        out += ["", "## The line: each cumulative build against the one before it", "",
                "One take, every build at every point in turn (`tools/bench/chain.py`). `*-alone` is one change on the unoptimized library, "
                "against `unoptimized`." + (" The commits of mdp of %s are on no kept line of its history: they cannot be built again." % (
                    " and ".join("`%s`" % s for s in source.get("gone", {})) ) if source.get("gone") else ""), "",
                "| build | mdp | this repository | what it adds |", "| --- | --- | --- | --- |"]
        sides = take.doc["sides"]
        out += ["| `%s` | `%s` | `%s` | %s |" % (s, sides[s]["mdp"][:12], sides[s]["bench"][:12], source["line"][s]) for s in take.order]
        out += ["", "### Rate", "", "Messages or requests a second; `bulk-*`: gigabytes of payload a second.", ""]
        out += line_table(take, line + alone, lambda t, p: t.rate_metric(p), previous)
        out += ["", "### CPU a message or request, ns (all threads of all processes; reported, decides nothing)", ""]
        out += line_table(take, line + alone, lambda t, p: "cpu_ns_per_unit", previous)
        out += ["", "### Peak resident memory of all processes of a run, bytes (reported)", ""]
        out += line_table(take, line + alone, lambda t, p: "rss_peak_bytes", {})
        latency = [p for p in take.points if take.median("optimized", p, "rtt_p99_us") is not None]
        out += ["", "### Round trip p99, us (reported)", "", "| build | " + " | ".join("`%s`" % p for p in latency) + " |",
                "| --- |" + " --- |" * len(latency)]
        out += ["| `%s` | " % side + " | ".join(amount(take.median(side, p, "rtt_p99_us")) for p in latency) + " |" for side in line]
    out += ["", "## Runs left out of the takes", ""] + left_out(takes) + ["", "## The commands", ""]
    for name, take in takes.items():
        out += ["`%s` ([`%s`](../../%s)):" % (name, source["takes"][name], source["takes"][name]), ""]
        out += ["    " + " ".join(t["command"]) for t in take.doc["takes"]]
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def main(argv):
    with open(SOURCE, "rb") as f:
        source = tomllib.load(f)
    if "--take" in argv:
        gone = set(source.get("gone", {}).values())
        files = [str(ROOT / path) for name, path in source["takes"].items() if name not in gone]
        again = [sys.executable, str(ROOT / "tools/bench/chain.py"), "again", *files, *argv[argv.index("--take") + 1:]]
        if subprocess.run(again).returncode:
            return 1
    takes = load_takes(source)
    problems = problems_of(source, takes, keys_of_version())
    if problems:
        for p in problems:
            print("optimizations: " + p, file=sys.stderr)
        return 1
    page = page_of(source, takes)
    if "--print" in argv:
        print(page, end="")
    elif "--check" in argv:
        if not PAGE.exists() or PAGE.read_text() != page:
            print("optimizations: %s is not what its sources give; run tools/results/optimizations.py" % PAGE, file=sys.stderr)
            return 1
        print("optimizations: ok (%d rows)" % len(source["row"]))
    else:
        PAGE.write_text(page)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
