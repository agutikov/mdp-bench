"""`run_benchmarks.sh quick BUILD [BUILD_B]`: the quick set, points of existing sweeps taken in one short pass (tools/bench/quick.toml,
docs/quick-set.md).

One build: a pass takes every point once (a round), in the order of the file; `--rounds N` takes N passes. Two builds (A and B): every point of a
round is taken on both, back to back, the order flipping with the round plus the number of the point (lib/ab.py), so a drift that is linear in
time cancels within the pairs. The runs are the runner's own (lib/runner.py): the same processes, collectors, run record and flags, with the point's
window and the flag `quick_override` (orientation only: never a result).

    DIR/a/<sweep>/<run-id>/, DIR/b/<sweep>/<run-id>/    the runner's run folders
    DIR/quick.json                                      the builds, the points, and per invocation (a take) the host state before and after,
                                                        the seconds each round took and the pairs it ran
    DIR/quick.md                                        the page (lib/quickset.py report)

`--report DIR` makes the page again; `--derive DIR...` writes the thresholds of the judging rule from takes of a build against itself.
"""
import copy
import json
import os
import statistics
import sys
import time
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(BENCH, "..", ".."))
for _p in (BENCH, os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "collect")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import fingerprint  # noqa: E402
import plan as planner  # noqa: E402
import sweep as sw  # noqa: E402
from lib import ab, ab_report, aggregate as ag, hostenv, noisebound, older, procs, runner, sides, store  # noqa: E402

SCHEMA = 1
FILE = "quick.json"
PAGE = "quick.md"
SET = os.path.join(BENCH, "quick.toml")
THRESHOLDS = os.path.join(BENCH, "quick_thresholds.toml")
NOISE = os.path.join(ROOT, "tools", "bench", "noise.json")
NAMES = ab.NAMES
VARIANT = ab.VARIANT
HISTOGRAM_STEP_PERCENT = 12.5
SPREAD_FACTOR = 2.0            # the keep threshold of a metric of a point: this many times its spread in takes of a build against itself
RATES = ("messages_per_s", "payload_gbytes_per_s")   # the metrics a change is judged by
LOWER_IS_BETTER = ("cpu_ns_per_unit", "rtt_p50_us", "rtt_p99_us", "rtt_p999_us")
LATENCY = ("rtt_p99_us", "rtt_p999_us")


class QuickError(Exception):
    pass


# ----------------------------------------------------------------------------------------------------------------- the set

class Point:
    def __init__(self, raw, where):
        for k in ("id", "sweep", "value", "warmup", "duration", "what"):
            if k not in raw:
                raise QuickError("%s: %s is required" % (where, k))
        self.id, self.sweep, self.value, self.what = raw["id"], raw["sweep"], raw["value"], raw["what"]
        self.pinned = dict(raw.get("pinned", {}))
        self.optional = bool(raw.get("optional", False))   # taken only when named (`--points`): not in the pass, not in its bound
        self.latency = bool(raw.get("latency", False))     # so few requests open that its rate is the inverse of a round trip: reported, not judged
        try:
            self.warmup_s, self.duration_s = sw.parse_seconds(raw["warmup"]), sw.parse_seconds(raw["duration"])
        except ValueError as e:
            raise QuickError("%s: %s" % (where, e))
        if self.warmup_s >= self.duration_s:
            raise QuickError("%s: the warm-up is inside the window and must be shorter than it" % where)

    def processes_of(self, load_sweep):
        s = self.sweep_of(load_sweep)
        return len(planner.expand(s)[0]["processes"])

    def sweep_of(self, load_sweep, rounds=1):
        """The sweep file with this point alone, its pinned parameters overridden and its window set."""
        s = load_sweep(self.sweep)
        try:
            s.vary_values = [sw.PARAMS[s.vary_param][0](self.value)]
            for k, v in self.pinned.items():
                s.pinned[k] = sw.PARAMS[k][0](v)
        except (KeyError, ValueError) as e:
            raise QuickError("%s: %s" % (self.id, e))
        s.variants = [VARIANT]
        s.repeats, s.warmup_s, s.duration_s = rounds, self.warmup_s, self.duration_s
        return s

    def quick_key(self):
        """The `quick` section of the run record (its schema holds these three); the point is named by the tag of the run's id."""
        return {"duration_s": self.duration_s, "warmup_s": self.warmup_s, "repeats": 1}


def load_set(path=SET):
    with open(path, "rb") as f:
        doc = tomllib.load(f)
    points = [Point(p, "%s: point %d" % (os.path.basename(path), i + 1)) for i, p in enumerate(doc.get("point", []))]
    ids = [p.id for p in points]
    if len(set(ids)) != len(ids):
        raise QuickError("%s: a point is listed twice" % path)
    for k in ("budget_s", "run_overhead_s", "process_overhead_s"):
        if not isinstance(doc.get(k), (int, float)):
            raise QuickError("%s: %s is required" % (path, k))
    return doc, points


def pass_of(points, wanted=None):
    """The points a take runs: the ones named, else every point that is not optional."""
    if wanted:
        return [p for p in points if p.id in wanted]
    return [p for p in points if not p.optional]


def planned_bound(doc, points, load_sweep):
    """Seconds one pass of one build takes at most: the windows plus the overhead of each run (no clock is read); optional points are not in the pass."""
    return sum(p.duration_s + doc["run_overhead_s"] + max(0, p.processes_of(load_sweep) - 2) * doc["process_overhead_s"] for p in pass_of(points))


# ----------------------------------------------------------------------------------------------------------------- the take

def runner_of(args, side, point, rounds, load_sweep, directory):
    a = copy.copy(args)
    a.side, a.runs_dir, a.tag = side, directory, "quick-" + point.id
    r = runner.Runner(a, point.sweep_of(load_sweep, rounds))
    r.quick = point.quick_key()
    older.use(r, side.bench_source)  # a build of an older tree is judged by that tree's tools
    return r


def runs_of(r):
    return {run["repeat"]: run for run in r.runs() if run["variant"] == VARIANT}


def identity_of(builds, names):
    return {n: (b.identity(n) if b is not None else None) for n, b in zip(names, builds)}


def open_document(directory, ids, points):
    path = os.path.join(directory, FILE)
    if not os.path.exists(path):
        return dict(ids, schema=SCHEMA, points=[p.id for p in points], takes=[])
    doc = load(directory)
    for n in NAMES:
        if (doc[n] or {}).get("address") != (ids[n] or {}).get("address"):
            raise QuickError("%s holds another build as side %s (use a directory of its own)" % (directory, n))
    return doc


def load(directory):
    path = os.path.join(directory, FILE)
    try:
        with open(path, encoding="utf8") as f:
            doc = json.load(f)
        if doc["schema"] != SCHEMA:
            raise QuickError("%s: schema %r is not %d" % (path, doc["schema"], SCHEMA))
        doc["a"], doc["b"], doc["points"], doc["takes"]
    except OSError as e:
        raise QuickError("%s: %s" % (path, e.strerror))
    except (ValueError, KeyError, TypeError) as e:
        raise QuickError("%s: not a take of the quick set (%s)" % (path, e))
    return doc


def save(directory, doc):
    os.makedirs(directory, exist_ok=True)
    tmp = os.path.join(directory, FILE + ".tmp")
    with open(tmp, "w", encoding="utf8") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    os.replace(tmp, os.path.join(directory, FILE))


def take(args, load_sweep, banner):
    """Takes the rounds and writes the page; the exit status."""
    try:
        doc, points = load_set(args.set)
        wanted = [x for x in (args.points or "").split(",") if x]
        unknown = [x for x in wanted if x not in [p.id for p in points]]
        if unknown:
            raise QuickError("no such point: %s" % ", ".join(unknown))
        points = pass_of(points, wanted)
        builds = [sides.Side(d) for d in args.builds]
        if not args.no_build and not args.dry_run:
            for b in builds:
                b.build()
        both = builds + [None] * (2 - len(builds))
        document = open_document(args.out, identity_of(both, NAMES), points) if not args.dry_run else None
    except (QuickError, sides.SideError, ab.AbError, OSError) as e:
        print("quick: %s" % e, file=sys.stderr)
        return 2
    rounds = args.rounds
    runners = []
    try:
        for p in points:
            runners.append([runner_of(args, b, p, rounds, load_sweep, os.path.join(args.out, n)) if b is not None else None
                            for n, b in zip(NAMES, both)])
    except QuickError as e:
        print("quick: %s" % e, file=sys.stderr)
        return 2
    first = runners[0][0]
    budget = max(r[0].runs()[0]["cpu_budget"] for r in runners)
    cpus = hostenv.parse_cpulist(args.cpus) if args.cpus else (hostenv.choose_cpus(budget, first.allowed)[0] or [])
    before = ab.host_state(cpus)
    head = ["quick set: %d points, %d round%s, %s" % (len(points), rounds, "" if rounds == 1 else "s",
                                                     "build %s" % sides.describe(identity_of(both, NAMES)["a"]) if len(builds) == 1 else
                                                     "A/B, A %s, B %s" % (sides.describe(identity_of(both, NAMES)["a"]), sides.describe(identity_of(both, NAMES)["b"]))),
            "QUICK override: short windows, one repeat per round; recorded in every run; never a result"]
    if before["orientation_only"]:
        head += ["ORIENTATION ONLY: " + "; ".join(before["reasons"])]
    banner(head)
    plans = [{n: runs_of(r) for n, r in zip(NAMES, rs) if r is not None} for rs in runners]
    if args.dry_run:
        for rnd in range(1, rounds + 1):
            for i, p in enumerate(points):
                order = ab.order_of(i, rnd) if len(builds) == 2 else "a"
                print("round %d %-10s order %s: %s" % (rnd, p.id, order, " ".join("%s/%s" % (n, runners[i][NAMES.index(n)].rid(plans[i][n][rnd])) for n in order)))
        return 0
    this = {"command": fingerprint.scrub(list(args.argv), [(ROOT, "<repo>"), (os.path.expanduser("~"), "~")]), "tools": runner.checkout_state(ROOT)["address"],
            "state_before": before, "state_after": None, "rounds": [], "pairs": []}
    document["takes"].append(this)
    save(args.out, document)
    procs.install_signal_handlers(lambda signal_name: (_ for _ in ()).throw(runner.Interrupted(signal_name)))
    counts = {}
    allowed = first.allowed
    try:
        for rnd in range(1, rounds + 1):
            started = time.monotonic()
            for i, p in enumerate(points):
                order = ab.order_of(i, rnd) if len(builds) == 2 else "a"
                ids = {n: runners[i][NAMES.index(n)].rid(plans[i][n][rnd]) for n in order}
                done = all(store.state_of(store.run_dir(runners[i][NAMES.index(n)].runs_dir, p.sweep, ids[n])) == "complete" for n in order)
                if done and not args.force:
                    print("round %d %s: skipped, already complete" % (rnd, p.id))
                    counts["skipped"] = counts.get("skipped", 0) + len(order)
                    continue
                for n in order:
                    r = runners[i][NAMES.index(n)]
                    r.a.force = True
                    print("round %d %-9s side %s:" % (rnd, p.id, n), end=" ", flush=True)
                    res = r.process_run(dict(plans[i][n][rnd]), i + 1, len(points))
                    counts[res] = counts.get(res, 0) + 1
                    os.sched_setaffinity(0, allowed)
                this["pairs"].append({"point": p.id, "sweep": p.sweep, "value": list(plans[i][order[0]][rnd]["vary"].values())[0],
                                      "round": rnd, "order": order, "a": ids.get("a"), "b": ids.get("b")})
                save(args.out, document)
            this["rounds"].append({"round": rnd, "seconds": round(time.monotonic() - started, 1)})
            print("round %d: %.1f s" % (rnd, this["rounds"][-1]["seconds"]))
            save(args.out, document)
    except runner.Interrupted as e:
        print("interrupted by %s: children killed, the run is marked incomplete" % e)
        counts["interrupted"] = 1
    finally:
        procs.kill_all()
        os.sched_setaffinity(0, allowed)
        this["state_after"] = ab.host_state(cpus)
        save(args.out, document)
    print("quick: %s" % ", ".join("%d %s" % (n, k) for k, n in sorted(counts.items())))
    seen = sorted({o for rs in runners for r in rs if r is not None for o in r.orientation_seen})
    if seen:
        banner(["ORIENTATION ONLY: " + "; ".join(seen), "not results"])
    if counts.get("interrupted"):
        return 130
    lines, status = report(args.out, args.set, args.thresholds, args.noise, args.target)
    with open(os.path.join(args.out, PAGE), "w", encoding="utf8") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[: args.show]))
    if counts.get("failed"):
        return 1
    return status or (3 if counts.get("refused") else 0)


# ----------------------------------------------------------------------------------------------------------------- the report

def metrics_of(klass):
    """The metrics a point is judged on: the class's primary one, CPU per unit and, for request/response, the tail."""
    return [ag.PRIMARY[klass], "cpu_ns_per_unit"] + (list(LATENCY) if klass == "reqresp" else [])


def read_thresholds(path):
    """{(point, metric): percent} of a thresholds file, or {} when there is none."""
    if not path or not os.path.exists(path):
        return {}
    with open(path, "rb") as f:
        doc = tomllib.load(f)
    return {(t["point"], t["metric"]): float(t["percent"]) for t in doc.get("threshold", [])}


class Data:
    """What a directory holds, by point: the used runs of each side, in the order of the rounds."""

    def __init__(self, directory, doc, points):
        self.doc, self.points = doc, points
        self.runs = {}
        for p in points:
            for n in NAMES:
                d = os.path.join(directory, n, p.sweep)
                self.runs[(p.id, n)] = {r["folder"]: r for r in ag.read_sweep(os.path.join(directory, n), p.sweep, True)} if os.path.isdir(d) else {}
        latest = {}
        for take_ in doc["takes"]:
            for pr in take_["pairs"]:
                latest[(pr["point"], pr["round"])] = pr
        self.pairs = {p.id: [latest[k] for k in sorted(latest, key=lambda k: k[1]) if k[0] == p.id] for p in points}

    def run(self, point, side, pair):
        folder = pair.get(side)
        return self.runs[(point, side)].get(folder) if folder else None

    def klass(self, point):
        for pair in self.pairs[point]:
            for n in NAMES:
                r = self.run(point, n, pair)
                if r is not None and r["bench"] is not None:
                    return r["bench"]["class"]
        return None

    def values(self, point, side, metric):
        out = []
        for pair in self.pairs[point]:
            r = self.run(point, side, pair)
            if r is not None and r["kind"] == "used" and r["metrics"][metric] is not None:
                out.append(r["metrics"][metric])
        return out

    def pair_ratios(self, point, metric):
        out = []
        for pair in self.pairs[point]:
            ra, rb = self.run(point, "a", pair), self.run(point, "b", pair)
            if all(r is not None and r["kind"] == "used" and r["metrics"][metric] for r in (ra, rb)):
                out.append(rb["metrics"][metric] / ra["metrics"][metric])
        return out

    def left_out(self, point):
        out = []
        for pair in self.pairs[point]:
            for n in NAMES:
                if pair.get(n) is None:
                    continue
                r = self.run(point, n, pair)
                if r is None:
                    out.append((n, pair["round"], "no run folder %s" % pair[n]))
                elif r["kind"] != "used":
                    out.append((n, pair["round"], "%s: %s" % (r["kind"], "; ".join(r["reasons"]))))
        return out


def number_text(x):
    return "%.0f" % x if abs(x) >= 1000 else "%.4g" % x


def spread_percent(values):
    """(largest - smallest) / median, percent."""
    if len(values) < 2:
        return None
    m = statistics.median(values)
    return (max(values) - min(values)) / m * 100 if m else None


def threshold_of(point, metric, klass, table, noise):
    """(percent, where it comes from): the file's, else the floor (the noise bound of the class, a histogram bucket for a round-trip percentile)."""
    floor = HISTOGRAM_STEP_PERCENT if metric in LATENCY else noise.classes[klass]
    if (point, metric) in table:
        return max(table[(point, metric)], floor), "measured spread"
    return floor, "floor (no measured spread)"


def judge(delta, metric, threshold):
    better = (delta < 0) if metric in LOWER_IS_BETTER else (delta > 0)
    if round(abs(delta), 6) <= threshold:
        return "within"
    return "better, beyond %g %%" % threshold if better else "worse, beyond %g %%" % threshold


def report(directory, set_path=SET, thresholds=None, noise_path=None, targets=()):
    """(lines, exit status): the page of a directory. Exit status 0; 1 when a rate of a throughput point is `worse` beyond its threshold or the targets
    named are not all `better` beyond theirs; 2 damaged or a point without a counted run. Every `worse` row is listed whatever it is of."""
    doc = load(directory)
    _, every = load_set(set_path)
    points = [p for p in every if p.id in doc["points"]]
    data = Data(directory, doc, points)
    noise = noisebound.load(noise_path or NOISE)
    table = read_thresholds(thresholds if thresholds is not None else THRESHOLDS)
    two = doc["b"] is not None
    problems, rows, worse, target_results = [], [], [], []
    judged = []   # the worse rows that count: a rate (RATES) of a point that is not a latency point
    wanted = {}
    for t in targets:
        pid, _, metric = t.partition(":")
        wanted[pid] = metric or None
    for t in wanted:
        if t not in [p.id for p in points]:
            problems.append("target %s is not a point of this take" % t)
    for p in points:
        klass = data.klass(p.id)
        if klass is None:
            problems.append("%s: no run record" % p.id)
            continue
        for n in NAMES[: 2 if two else 1]:
            if not data.values(p.id, n, ag.PRIMARY[klass]):
                problems.append("%s: no counted run on side %s" % (p.id, n))
        row = {"point": p, "klass": klass, "metrics": []}
        for metric in metrics_of(klass):
            a = data.values(p.id, "a", metric)
            if not a:
                continue
            m = {"metric": metric, "a": statistics.median(a), "a_spread": spread_percent(a), "n": len(a)}
            if two:
                b = data.values(p.id, "b", metric)
                if not b:
                    continue
                m["b"] = statistics.median(b)
                m["delta"] = (m["b"] / m["a"] - 1) * 100 if m["a"] else 0.0
                ratios = data.pair_ratios(p.id, metric)
                m["pairs"] = (min(ratios), max(ratios)) if ratios else None
                m["pair_spread"] = (max(ratios) - min(ratios)) * 100 if len(ratios) > 1 else None
                m["threshold"], m["threshold_from"] = threshold_of(p.id, metric, klass, table, noise)
                m["judgement"] = judge(m["delta"], metric, m["threshold"])
                if m["judgement"].startswith("worse"):
                    worse.append((p.id, metric, m))
                    if metric in RATES and not p.latency:
                        judged.append((p.id, metric, m))
                if p.id in wanted and (wanted[p.id] or ag.PRIMARY[klass]) == metric:
                    target_results.append((p.id, metric, m))
            row["metrics"].append(m)
        rows.append(row)
    lines = ["# Quick set: %s" % ("A/B" if two else "one build"), "",
             "A: %s" % sides.describe(doc["a"])] + (["B: %s" % sides.describe(doc["b"])] if two else []) + [""]
    lines += ["**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.", "",
              "## Takes", "", "| take | rounds | seconds per round | before | after |", "| --- | --- | --- | --- | --- |"]
    for i, t in enumerate(doc["takes"], 1):
        lines.append("| %d | %d | %s | %s | %s |" % (i, len(t["rounds"]), ", ".join("%g" % r["seconds"] for r in t["rounds"]), ab_state(t["state_before"]), ab_state(t["state_after"])))
    lines += [""] + ["    %s" % " ".join(t["command"]) for t in doc["takes"] if t.get("command")] + [""]
    if problems:
        lines += ["## No judgement", ""] + ["* " + x for x in problems] + [""]
    if worse:
        lines += ["## Worse beyond the threshold", ""] + ["* %s %s: %+.1f %% (threshold %g %%)" % (pid, metric, m["delta"], m["threshold"]) for pid, metric, m in worse] + [""]
    if wanted:
        kept = all(m["judgement"].startswith("better") for _p, _m, m in target_results) and len(target_results) == len(wanted) and not judged
        lines += ["## Keep rule", "", "targets: %s; each must be `better` beyond its threshold and no rate of a throughput point `worse` beyond its own "
                  "(CPU, round trips and the rates of the latency points are reported and decide nothing): **%s**" % (
            ", ".join(sorted(wanted)), "kept" if kept else "not kept"), ""]
        for pid, metric, m in target_results:
            lines.append("* %s %s: %+.1f %%, %s" % (pid, metric, m["delta"], m["judgement"]))
        lines.append("")
    else:
        kept = None
    if two:
        lines += ["## Every point and metric", "", "| point | metric | A median | B median | delta | pair ratios | threshold | judgement |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for row in rows:
            for m in row["metrics"]:
                pairs = "%.3f .. %.3f" % m["pairs"] if m["pairs"] else "no pair"
                lines.append("| %s | %s | %s | %s | %+.1f %% | %s | %g %% (%s) | %s |" % (row["point"].id, m["metric"], number_text(m["a"]), number_text(m["b"]), m["delta"],
                                                                                          pairs, m["threshold"], m["threshold_from"], m["judgement"]))
    else:
        lines += ["## The points", "", "| point | what | window | metric | median | least .. largest | spread | rounds |", "| --- | --- | --- | --- | --- | --- | --- | --- |"]
        for row in rows:
            p = row["point"]
            for m in row["metrics"]:
                vals = data.values(p.id, "a", m["metric"])
                lines.append("| %s | %s | %g s (%g s warm-up) | %s | %s | %s .. %s | %s | %d |" % (
                    p.id, p.what, p.duration_s, p.warmup_s, m["metric"], number_text(m["a"]), number_text(min(vals)), number_text(max(vals)),
                    "%.1f %%" % m["a_spread"] if m["a_spread"] is not None else "one round", m["n"]))
    outs = [(p.id, n, r, why) for p in points for n, r, why in data.left_out(p.id)]
    if outs:
        lines += ["", "## Runs left out", "", "| point | side | round | why |", "| --- | --- | --- | --- |"] + ["| %s | %s | %d | %s |" % (a, b, c, d.replace("|", "/")) for a, b, c, d in outs]
    status = 2 if problems else 1 if judged or (wanted and not kept) else 0
    return lines, status


def ab_state(s):
    return ab_report.state_text(s)


# ----------------------------------------------------------------------------------------------------------------- the thresholds

def derive(directories, out, set_path=SET):
    """Writes the thresholds file from takes of a build against itself: per point and metric, SPREAD_FACTOR times the largest spread of the pair
    ratios (largest minus least, percent) seen in any of the directories; the floor is applied when the file is read."""
    _, every = load_set(set_path)
    spreads, rounds, state = {}, {}, set()
    for d in directories:
        doc = load(d)
        if doc["a"]["address"] != doc["b"]["address"]:
            raise QuickError("%s: the two sides are different builds: thresholds come from a build against itself" % d)
        data = Data(d, doc, [p for p in every if p.id in doc["points"]])
        for t in doc["takes"]:
            state.add(ab_state(t["state_before"]))
        for p in data.points:
            klass = data.klass(p.id)
            for metric in metrics_of(klass):
                ratios = data.pair_ratios(p.id, metric)
                if len(ratios) > 1:
                    spreads.setdefault((p.id, metric), []).append((max(ratios) - min(ratios)) * 100)
                    rounds[(p.id, metric)] = rounds.get((p.id, metric), 0) + len(ratios)
    lines = ["# The keep thresholds of the quick set: %g times the largest spread of the pair ratios of a build against itself, per point and metric." % SPREAD_FACTOR,
             "# Taken by `run_benchmarks.sh quick --derive DIR...`; read with a floor (the class's noise bound, a histogram bucket for a round-trip percentile).",
             "# Host state of the takes: %s" % "; ".join(sorted(state)), ""]
    for (pid, metric), vals in sorted(spreads.items(), key=lambda kv: ([p.id for p in every].index(kv[0][0]), kv[0][1])):
        lines += ["[[threshold]]", 'point = "%s"' % pid, 'metric = "%s"' % metric, "percent = %.1f" % (SPREAD_FACTOR * max(vals)),
                  "spread = %.1f              # the largest spread seen, in %d pairs of %d take%s" % (max(vals), rounds[(pid, metric)], len(vals), "" if len(vals) == 1 else "s"), ""]
    with open(out, "w", encoding="utf8") as f:
        f.write("\n".join(lines))
    return len(spreads)
