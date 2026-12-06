"""The upper bound of a pass of the suite, from the manifest and the constants of its `[cost]` table: no clock is read, so a test can hold it.

A pass is a list of items; each costs, at most:

* a sweep or drift item: for every run it starts, the run's load window (`duration_s`, the warm-up is inside it: `--warmup` leaves the first part of the generation out
  of the rates) plus its overhead (the part of a run that is not its window: the neighbour reading, the start of the processes, the drain, the collectors, the
  record, the environment's checks): `run_overhead_s` for a pair of processes and `process_overhead_s` for each more (a run with eight requesters starts nine);
  tools/bench/suite_cost.py measures both from the run folders; a run that offers a rate of the closed-loop maximum (driver `calibrate`)
  takes a closed-loop run of its point first (once for the repeats of a point and variant): the window plus `calibration_overhead_s`; a run with a shim lasts `plan.SHIM_TAIL_S` (30 s) beyond its window, a driver that restarts a peer adds
  the time the peer stays down and, for request/response, `restart_tail_s` (the requesters wait out what was in flight). At the quick scale the window is the runner's quick window and the runs are those of `quick_only`.
* `build`: `build_s` (the programs are built before; a first build is compile time and not in the bound); `env`: `capture_s`; a probe: its points, each 2 s of load, the
  linger it is given (default 12 s) and `probe_overhead_s`; a profile job: the `seconds` of its `quick` table at the quick scale (one take, short windows; `suite_cost.py profile JOB` takes it), else its `take_s`, the seconds a full take
  and a short one may take (`suite_cost.py profile --scale full JOB`); an `auto-` job, which has none, `profile_full_s` and `profile_short_s`. The `auto-` jobs are decided from the data of a run: a full pass that
  profiles is counted with one full take for each sweep of the selection rule.
* every point is counted with its largest number of repeats (the sweep file's): that is the upper bound. At the full scale `lines` also prints the **expected** pass,
  in which a point that may stop (suite_manifest.settles) is repeated as far as the stop rule (lib/settle.py, the manifest's noise file) would have taken the committed
  runs of that point (`results/<sweep>.runs.csv`; a point with no committed run takes every repeat), and holds both to `[full] budget_s`;
* the validation checks have no bound here (they judge at their own windows and are off by default): a pass that takes them says so.

A run that does not end by itself costs more (the runner declares it stuck 60 s after its window and the suite takes it again once);
those are failures, not part of the bound, and `plan` says so. With `--jobs N` the items of a stretch between two alone items are bounded by the list-scheduling bound
`W / N + (1 - 1/N) x CP` (W the stretch's work, CP its longest chain of waits); the alone items add up.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, BENCH)
from lib import runner, settle, suite_manifest as sm, suite_schedule  # noqa: E402
planner = sm.planner
RESULTS = os.path.join(sm.ROOT, "results")

PROBE_LOAD_S = 2.0   # eviction_probe.py: the requesters run 2 s
PROBE_LINGER_S = 12.0
PROBE_PEERS = (1, 8, 64)
COST_NOTE = "validation checks are not in the bound (off by default; they judge at their own windows)"


def run_overhead(m, processes):
    """The overhead of a run of `processes` processes beyond its window: `run_overhead_s` for the two of a pair, `process_overhead_s` for each more."""
    return m.cost["run_overhead_s"] + max(0, processes - 2) * m.cost["process_overhead_s"]


def window_of(run, scale):
    return runner.QUICK["duration_s"] if scale == "quick" else run["duration_s"]


def runs_of(item, variants=None, scale="full", smoke=False, keep=None):
    """The planned runs of a sweep or drift item, as the suite takes them at `scale`; `keep(entry, run)` False leaves a run out."""
    out = []
    for r in item.get("runs", []):
        if smoke and item.get("smoke", {}).get("only") is not None:
            r = dict(r, only=item["smoke"]["only"])
        got = sm.selected_runs(sm.quick_entry(r) if scale == "quick" else r) or []
        out += [x for x in got if (not variants or x["variant"] in variants) and (keep is None or keep(r, x))]
    return out


class Expected:
    """Which runs the expected full pass takes: all of an entry whose points take every repeat; else those the stop rule would not have left out of the committed runs."""

    def __init__(self, m, results=RESULTS):
        self.rule = settle.Rule.load(os.path.join(sm.ROOT, m.settle["noise"]), m.settle["min_repeats"])
        self.results = results
        self.tables = {}

    def table(self, sweep):
        if sweep not in self.tables:
            self.tables[sweep] = settle.committed(self.results, sweep)
        return self.tables[sweep]

    def keep(self, item):
        def keep(entry, run):
            return not sm.settles(item, entry) or settle.expected_taken(self.rule, run, self.table(run["sweep"]))
        return keep


PARTS = ("windows", "fixed", "tails")   # what the seconds of a run are made of: its load windows (a calibration's too), the fixed cost beyond them, the shim and restart tails


def sweep_item_seconds(m, item, variants=None, scale="full", keep=None, parts=None):
    """(seconds, runs): the bound of a sweep or drift item; with `keep` (Expected.keep) of the runs it keeps; `parts` (a dict) collects the seconds of each of PARTS."""
    c = m.cost
    got, calibrated = dict.fromkeys(PARTS, 0.0), set()
    runs = runs_of(item, variants, scale, keep=keep)
    for run in runs:
        d = window_of(run, scale)
        got["windows"] += d
        got["fixed"] += run_overhead(m, len(run["processes"]))
        if any(pr["name"] == "shim" for pr in run["processes"]):   # the shim ends SHIM_TAIL_S after the window, and the run waits for it
            got["tails"] += planner.SHIM_TAIL_S
        restarts = [x for x in run["drivers"] if x["kind"] == "restart"]
        if restarts:   # the peer stays down; then the requesters of a request/response run wait out what was in flight (measured: `restart_tail_s`)
            got["tails"] += sum(x["down_s"] for x in restarts) + (c["restart_tail_s"] if run["params"]["pattern"] == "reqresp" else 0.0)
        if any(x["kind"] == "calibrate" for x in run["drivers"]):
            key = (run["sweep"], run["variant"], str(run["vary"]))
            if key not in calibrated:   # the calibration of a point and variant is kept for its repeats
                calibrated.add(key)
                got["windows"] += d
                got["fixed"] += c["calibration_overhead_s"]
    if parts is not None:
        for k in PARTS:
            parts[k] = parts.get(k, 0.0) + got[k]
    return sum(got.values()), len(runs)


def taken_apart(m, running, variants=None, scale="full", expected=None):
    """The seconds of a pass by what they are spent on, [(name, seconds)]: they add up to the sequential bound (with the `auto-` jobs)."""
    parts, other = dict.fromkeys(PARTS, 0.0), 0.0
    profile = 0.0
    for item in running:
        if item["kind"] in ("sweep", "drift"):
            sweep_item_seconds(m, item, variants, scale, keep=expected.keep(item) if expected else None, parts=parts)
        elif item["kind"] == "profile":
            profile += profile_seconds(m, item, scale)
        else:
            other += item_seconds(m, item, variants, scale)[0] or 0.0
    return [("load windows of the runs", parts["windows"]), ("fixed cost of the runs beyond their windows", parts["fixed"]), ("tails of the shim and restart runs", parts["tails"]),
            ("profile jobs", profile), ("`auto-` profile jobs at most", auto_seconds(m, running, scale)[1]), ("build, captures and probe", other)]


def probe_seconds(m, item, scale="full"):
    cmd = sm.quick_command(item) if scale == "quick" else item["command"]
    text = " ".join(cmd)
    peers = re.search(r"--peers[ =]([\d,]+)", text)
    linger = re.search(r"--linger[ =]([\d.]+)", text)
    points = len(peers.group(1).split(",")) if peers else len(PROBE_PEERS)
    return points * (PROBE_LOAD_S + (float(linger.group(1)) if linger else PROBE_LINGER_S) + m.cost["probe_overhead_s"])


def profile_seconds(m, item, scale="full"):
    c = m.cost
    if scale == "quick" and "quick" in item:   # a job named with --item that is not in the quick selection is bounded as a full take
        return item["quick"]["seconds"]
    t = item.get("take_s") or {"full": c["profile_full_s"], "short": c["profile_short_s"]}   # no take_s: an `auto-` job
    first = t["short"] if item.get("short") else t["full"]
    return first + ((item["takes"] - 1) * t["short"] if item["takes"] > 1 else 0)


def auto_seconds(m, running, scale="full"):
    """(jobs, seconds) the `auto-` profile jobs of the selection rule add to a full pass at most: one full take for each sweep of the rule, when a profile item runs
    (the suite decides them from the data of the run, so no plan holds them)."""
    if scale != "full" or not any(i["kind"] == "profile" and not i.get("auto") for i in running):
        return 0, 0.0
    n = len(m.rule.get("sweeps", []))
    return n, n * m.cost["profile_full_s"]


def item_seconds(m, item, variants=None, scale="full", expected=None):
    """(seconds, sweep runs) one item takes at most, or, with `expected` (Expected), in the expected pass; None for an item that has no bound (a validation check)."""
    kind = item["kind"]
    if kind in ("sweep", "drift"):
        return sweep_item_seconds(m, item, variants, scale, keep=expected.keep(item) if expected else None)
    if kind == "build":
        return m.cost["build_s"], 0
    if kind == "env":
        return m.cost["capture_s"], 0
    if kind == "probe":
        return probe_seconds(m, item, scale), 0
    if kind == "profile":
        return profile_seconds(m, item, scale), 0
    return None, 0


def sequential(m, items, variants=None, scale="full", expected=None):
    """{id: (seconds, runs)} of the items, and the total seconds (an item with no bound adds nothing); with `expected` (Expected) of the expected pass."""
    per = {i["id"]: item_seconds(m, i, variants, scale, expected) for i in items}
    return per, sum(v[0] for v in per.values() if v[0] is not None)


def parallel(m, items, per, sched):
    """The bound of a pass with the lanes of `sched` (suite_schedule.make over the same items), or None when the host holds no lanes. The alone items add up; a stretch
    of lane items between two of them takes at most W/n + (1 - 1/n) x CP."""
    if sched["refused"]:
        return None
    n = sched["n"]
    total, stretch = 0.0, []

    def close():
        if not stretch:
            return 0.0
        ids = {i["id"] for i in stretch}
        work = sum(per[i["id"]][0] or 0.0 for i in stretch)
        longest = {}
        for i in stretch:
            before = [longest[x] for x in (sched["info"][i["id"]]["after"] or []) if x in ids]
            longest[i["id"]] = (per[i["id"]][0] or 0.0) + max(before or [0.0])
        return work / n + (1 - 1.0 / n) * max(longest.values())
    for i in items:
        if sched["info"][i["id"]]["alone"]:
            total += close() + (per[i["id"]][0] or 0.0)
            stretch = []
        else:
            stretch.append(i)
    return total + close()


def minutes(seconds):
    return "%.1f min" % (seconds / 60.0) if seconds < 7200 else "%.1f h" % (seconds / 3600.0)


def lines(m, running, variants, scale, jobs, pool, reserved, own_original_build):
    """The lines `plan` prints under its table: the bound of the pass (sequential, and with lanes: the `--jobs` of the plan, or at the quick scale what the default of this host
    would be), what it holds and what it leaves out, and, at the quick scale, the budget the bound of the plan is held to. `running` are the items that would run."""
    per, total = sequential(m, running, variants, scale)
    runs = sum(v[1] for v in per.values())
    kinds = {}
    for i in running:
        s = per[i["id"]][0]
        if s is not None:
            kinds[i["kind"]] = kinds.get(i["kind"], 0.0) + s
    auto, autos = auto_seconds(m, running, scale)
    total += autos
    parts = ", ".join("%s %s" % (k, minutes(v)) for k, v in sorted(kinds.items(), key=lambda kv: -kv[1]))
    if auto:
        parts += ", at most %d `auto-` profile jobs %s" % (auto, minutes(autos))
    out = ["upper bound of the pass%s, from the manifest's `[cost]` constants and the sweep files (no clock; `python3 tools/bench/suite_cost.py bound%s` re-takes it): "
           "sequential %s (%d sweep runs; %s)" % (", every point at its largest number of repeats" if scale == "full" else "", " --scale quick" if scale == "quick" else "", minutes(total), runs, parts)]
    shown = jobs if jobs > 1 else (suite_schedule.default_jobs(pool) if pool and scale == "quick" else 1)
    par = None
    if pool and shown > 1:
        sched = suite_schedule.make(running, shown, pool, reserved, own_original_build)
        par = parallel(m, running, per, sched)
        out.append("  with --jobs %d%s: %s" % (shown, " (the default of the quick scale on this host)" if not jobs > 1 else "", sched["refused"] if par is None else minutes(par)))
    out.append("  not in the bound: %s; a run that does not end by itself (stuck 60 s after its window, then taken again once); an item that fails in a lane and is taken again alone; "
               "building the programs; the host being slower than the one `[cost]` was measured on" % COST_NOTE)
    if scale == "full":
        eper, etotal = sequential(m, running, variants, scale, Expected(m))
        etotal += autos
        out.insert(1, "  expected, a point that may stop doing as its committed runs did (`results/<sweep>.runs.csv`; a point with none takes every repeat; the items with "
                   "`all_repeats` take every repeat): sequential %s (%d sweep runs)" % (minutes(etotal), sum(v[1] for v in eper.values())))
        budget = m.full["budget_s"]

        def held(seconds):
            return "fits it" if seconds <= budget else "EXCEEDS it by %s" % minutes(seconds - budget)
        out.insert(2, "  budget of the full scale: %s (`[full] budget_s`): the upper bound %s, the expected pass %s" % (minutes(budget), held(total), held(etotal)))
    if scale == "quick":
        budget = m.quick["budget_s"]
        bound = par if jobs > 1 and par is not None else total
        out.append("  budget of the quick scale: %s; the bound of this plan (%s) %s it" % (
            minutes(budget), "--jobs %d" % jobs if jobs > 1 else "--jobs 1: sequential", "fits" if bound <= budget else "EXCEEDS"))
    return out
