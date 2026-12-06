"""`report.py --ab DIR`: the delta of build B over build A in an interleaved take (lib/ab.py), per point and metric.

Per point (sweep, value) and metric: the ratio of the median of B's counted runs over A's (the quantity of the suite's
`compare`), the least and the largest ratio within a pair (the spread of the delta), the bound of the noise file (the
class's, or the point's own) and the judgement: `within` when |ratio - 1| is not above the bound, else `better` or `worse`
and whether it is beyond the keep threshold, which is the bound for a result and twice the bound while a run of the point
is orientation only. The round-trip percentiles come from histograms whose buckets are 12.5 % wide (8 per octave), so their
bound is not less than that.

Which runs count is the report's rule (lib/aggregate.py). Exit status: 0 the primary metric of every point is within its
bound; 1 at least one is outside; 2 not an A/B directory, damaged records, or a point without a counted run on a side.
Lines of other metrics outside their bounds are counted and do not set the status.
"""
import json
import os

from lib import ab, aggregate as ag, sides

HISTOGRAM_STEP_PERCENT = 12.5
LATENCY = ("rtt_p50_us", "rtt_p99_us", "rtt_p999_us")
HIGHER_IS_BETTER = ("messages_per_s", "payload_gbytes_per_s")


def number_text(x):
    return "%.0f" % x if abs(x) >= 1000 else "%.4g" % x


def latest_pairs(doc):
    """{(sweep, value): {repeat: pair}} in the order the points first appear; a pair taken again replaces the earlier one."""
    points = {}
    for take in doc["takes"]:
        for p in take["pairs"]:
            points.setdefault((p["sweep"], json.dumps(p["value"], sort_keys=True)), {})[p["repeat"]] = p
    return points


class Point:
    def __init__(self, sweep, pairs, runs):
        self.sweep = sweep
        self.pairs = [pairs[k] for k in sorted(pairs)]
        self.value = self.pairs[0]["value"]
        self.runs = [{n: runs[n].get(p[n]) for n in ab.NAMES} for p in self.pairs]
        known = [r for pair in self.runs for r in pair.values() if r is not None and r["bench"] is not None]
        self.klass = known[0]["bench"]["class"] if known else None
        self.param = known[0]["bench"]["parameter"] if known else None

    def name(self):
        return "%s %s" % (self.sweep, ag.value_text(self.param, self.value) if self.param else json.dumps(self.value))

    def used(self, side):
        return [pair[side] for pair in self.runs if pair[side] is not None and pair[side]["kind"] == "used"]

    def orientation(self):
        return any(r["orientation"] for n in ab.NAMES for r in self.used(n))


def judge_metric(point, metric, noise):
    """The row of one metric of a point, or None when a side has no number of it."""
    values = {n: [r["metrics"][metric] for r in point.used(n) if r["metrics"][metric] is not None] for n in ab.NAMES}
    if not values["a"] or not values["b"]:
        return None
    a, b = ag.stats_of(values["a"])["median"], ag.stats_of(values["b"])["median"]
    if a == 0:
        return None
    within_pairs = []
    for pair in point.runs:
        if all(pair[n] is not None and pair[n]["kind"] == "used" and pair[n]["metrics"][metric] is not None for n in ab.NAMES) and pair["a"]["metrics"][metric]:
            within_pairs.append(pair["b"]["metrics"][metric] / pair["a"]["metrics"][metric])
    bound, what = noise.bound(point.sweep, point.klass, ab.VARIANT, ab.VARIANT, ag.value_text(point.param, point.value))
    if metric in LATENCY and bound < HISTOGRAM_STEP_PERCENT:
        bound, what = HISTOGRAM_STEP_PERCENT, "histogram bucket"
    ratio = b / a
    delta = (ratio - 1) * 100
    outside = round(abs(delta), 6) > bound
    keep = 2 * bound if point.orientation() else bound
    if not outside:
        judgement = "within"
    else:
        judgement = "%s; %s the keep threshold %g %%%s" % ("better" if (delta > 0) == (metric in HIGHER_IS_BETTER) else "worse",
                                                         "beyond" if round(abs(delta), 6) > keep else "not beyond", keep,
                                                         " (orientation only)" if point.orientation() else "")
    return {"metric": metric, "a": a, "b": b, "delta": delta, "pairs": within_pairs, "bound": bound, "bound_what": what, "outside": outside,
            "judgement": judgement}


def left_out(point):
    """[(side, repeat, why)] of the runs of a point that are in no median."""
    out = []
    for pair, p in zip(point.runs, point.pairs):
        for n in ab.NAMES:
            r = pair[n]
            if r is None:
                out.append((n, p["repeat"], "no run folder %s" % p[n]))
            elif r["kind"] != "used":
                out.append((n, p["repeat"], "%s: %s" % (r["kind"], "; ".join(r["reasons"]))))
    return out


def failed_verdicts(point, side):
    names = set()
    for pair in point.runs:
        r = pair[side]
        for reason in (r["reasons"] if r is not None else []):
            if reason.startswith("verdict_failed: "):
                names.update(v.strip() for v in reason[len("verdict_failed: "):].split(","))
    return names


def state_text(s):
    if s is None:
        return "not recorded"
    governor = ", ".join("%s x%d" % (k, s["governor"][k]) for k in sorted(s["governor"])) or "unknown"
    load = "/".join("%g" % x for x in s["load_average"]) if s["load_average"] else "unknown"
    return "AC %s, profile %s, governor %s, load %s" % ({True: "on", False: "off"}.get(s["ac_online"], "unknown"), s["platform_profile"] or "unknown", governor, load)


def report(directory, shown, orientation, noise):
    """(lines, exit status). `shown`: the directory as the page names it."""
    doc = ab.load(directory)
    keys = latest_pairs(doc)
    runs = {}
    for sweep in sorted({k[0] for k in keys}):
        runs[sweep] = {}
        for n in ab.NAMES:
            d = os.path.join(directory, n, sweep)
            runs[sweep][n] = {r["folder"]: r for r in ag.read_sweep(os.path.join(directory, n), sweep, orientation)} if os.path.isdir(d) else {}
    points = [Point(sweep, pairs, runs[sweep]) for (sweep, _v), pairs in keys.items()]
    points.sort(key=lambda p: (p.sweep, ag.value_key(p.value)))

    problems, rows, outs, one_sided = [], [], [], []
    for p in points:
        outs += [(p.name(), side, repeat, why) for side, repeat, why in left_out(p)]
        problems += ["%s: side %s repeat %d is damaged" % (p.name(), side, repeat) for side, repeat, why in left_out(p) if why.startswith(("damaged", "no run folder"))]
        only = failed_verdicts(p, "a") ^ failed_verdicts(p, "b")
        one_sided += ["%s: %s fails on side %s only" % (p.name(), v, "a" if v in failed_verdicts(p, "a") else "b") for v in sorted(only)]
        empty = [n for n in ab.NAMES if not p.used(n)]
        if empty:
            problems.append("%s: no counted run on side %s" % (p.name(), " and ".join(empty)))
            continue
        for metric, _unit, _what in ag.METRICS:
            row = judge_metric(p, metric, noise)
            if row is not None:
                rows.append((p, row))
    if not points:
        problems.append("no pair was taken")

    primary = [(p, r) for p, r in rows if r["metric"] == ag.PRIMARY[p.klass]]
    primary_out = [(p, r) for p, r in primary if r["outside"]]
    other_out = [(p, r) for p, r in rows if r["outside"] and r["metric"] != ag.PRIMARY[p.klass]]

    lines = ["# A/B take: %s" % shown, "",
             "A: %s" % sides.describe(doc["a"]), "B: %s" % sides.describe(doc["b"]), "",
             "Delta: the median of B's counted runs over A's, minus one. Pair ratios: the least and the largest B/A within a pair. Bound: the noise "
             "bound of `%s` (the state of its takes: %s), not less than %g %% for a round-trip percentile. Primary metric: %s." % (
                 os.path.basename(noise.path), noise.state.split(":")[0], HISTOGRAM_STEP_PERCENT,
                 ", ".join("%s of class %s" % (ag.PRIMARY[k], k) for k in ag.CLASSES)), "",
             "## Takes", "", "| take | pairs | before | after |", "| --- | --- | --- | --- |"]
    lines += ["| %d | %d | %s | %s |" % (i, len(t["pairs"]), state_text(t["state_before"]), state_text(t["state_after"])) for i, t in enumerate(doc["takes"], 1)]
    lines += [""] + ["    %s" % " ".join(t["command"]) for t in doc["takes"] if t.get("command")] + [""]
    if any(t["state_before"]["orientation_only"] for t in doc["takes"]):
        lines += ["**Orientation only**: " + "; ".join(sorted({x for t in doc["takes"] for x in t["state_before"]["reasons"]})) + ".", ""]
    lines += ["## Summary", "",
              "%d points: primary metric within the bound at %d, outside at %d, no judgement at %d; %d lines of other metrics outside their bounds; "
              "%d runs left out; %d verdicts that failed on one side only." % (
                  len(points), len(primary) - len(primary_out), len(primary_out), len(points) - len(primary), len(other_out), len(outs), len(one_sided)), ""]
    for title, found in (("Primary metric outside its bound", primary_out), ("Other metrics outside their bounds", other_out)):
        if found:
            lines += ["## %s" % title, ""] + ["* %s %s: %+.1f %% (bound %g %%), %s" % (p.name(), r["metric"], r["delta"], r["bound"], r["judgement"]) for p, r in found] + [""]
    if one_sided:
        lines += ["## Verdicts that failed on one side only", ""] + ["* " + x for x in one_sided] + [""]
    if problems:
        lines += ["## No judgement", ""] + ["* " + x for x in problems] + [""]
    lines += ["## Every point and metric", "", "| point | metric | A median | B median | delta | pair ratios | bound | judgement |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for p, r in rows:
        ratios = "%.3f .. %.3f" % (min(r["pairs"]), max(r["pairs"])) if r["pairs"] else "no pair"
        lines.append("| %s | %s | %s | %s | %+.1f %% | %s | %g %% | %s |" % (p.name(), r["metric"], number_text(r["a"]), number_text(r["b"]), r["delta"], ratios, r["bound"], r["judgement"]))
    if outs:
        lines += ["", "## Runs left out", "", "| point | side | repeat | why |", "| --- | --- | --- | --- |"]
        lines += ["| %s | %s | %d | %s |" % (name, side, repeat, why.replace("|", "/")) for name, side, repeat, why in outs]
    return lines, 2 if problems else 1 if primary_out else 0
