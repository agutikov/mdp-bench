"""When a point stops being repeated: the rule, a pure function of the runs taken (no clock, no process, nothing random).

A point is a variant at a value of a sweep. A repeat above the smallest number of repeats is **not taken** when the counted runs of the repeats before it settle the
point: there are at least that smallest number of them, and the spread of their primary metric, (largest - smallest) / median, is within the point's bound of a noise
file (the class's bound, or the larger one the file lists for the point). The statistic and the comparison (to six decimals of a per cent) are those of the bound's own
derivation (tools/bench/noise.py). A range never shrinks as runs are added, so most points settle at the smallest number or take every repeat.

A run is counted when the report would put its number into a median: complete, with the primary metric, no failed verdict and no flag, except the flags of an
orientation run when every run of the point that could count is an orientation one (a point that has a run that is a result counts only such runs), and except
`collector_missing` for iperf2, which has no collectors (tools/bench/ceilings.py reads its runs so).

The rule decides repeat k from the runs of the repeats before it and nothing else, so a pass that is resumed decides what the interrupted one would have; a run that
was taken is never discarded by it. What holds for a finished item, whatever happened on the way (`problems`): every planned repeat is complete, or the runs of the
repeats before it settle the point.
"""
import csv
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
from lib import aggregate as ag, noisebound as nz, store  # noqa: E402

MIN_REPEATS = 3  # the smallest number of repeats a point may stop at: noise.py takes no spread of fewer (the suite's manifest may ask for more)
DECIMALS = 6     # of a per cent, as noise.py compares


def spread_percent(values):
    """(largest - smallest) / median, per cent; None for fewer than two values or a median of 0."""
    if len(values) < 2:
        return None
    med = statistics.median(values)
    return None if med == 0 else 100.0 * (max(values) - min(values)) / med


def within(spread, bound_percent):
    return spread is not None and round(spread, DECIMALS) <= bound_percent


class Judgement:
    """What the runs given say of a point: how many count, their spread, the bound it is held to, and whether they settle it."""

    def __init__(self, values, bound_percent, minimum):
        self.counted = len(values)
        self.spread = spread_percent(values)
        self.bound = bound_percent
        self.settled = self.counted >= minimum and within(self.spread, bound_percent)

    def text(self):
        s = "no spread" if self.spread is None else "spread %.2f %%" % self.spread
        return "%d counted, %s, bound %g %%" % (self.counted, s, self.bound)


def _value_of(info):
    """(primary value, is a result) of one run folder as aggregate.read_run read it in orientation mode; None when the run does not count."""
    b = info["bench"]
    if info["state"] != "complete" or info["metrics"] is None or b is None:
        return None
    iperf = str(b["variant"]).startswith("iperf")
    reasons = [r for r in info["reasons"] if not (iperf and r.startswith("collector_missing"))]
    if reasons:
        return None
    v = info["metrics"].get(ag.PRIMARY[b["class"]])
    if v is None:
        return None
    flags = [f["flag"] for f in b["flags"] if not (iperf and f["flag"] == "collector_missing")]
    return v, not flags and not info["orientation"]


def counted_values(infos):
    """The primary values of the runs of one point that count (see the module's text), in the order given."""
    got = [x for x in (_value_of(i) for i in infos) if x is not None]
    if any(result for _, result in got):
        got = [x for x in got if x[1]]
    return [v for v, _ in got]


def point_of(run):
    """(sweep, variant, value text) of a planned run: how a noise file names a point."""
    param, value = list(run["vary"].items())[0]
    return run["sweep"], run["variant"], ag.value_text(param, list(value) if isinstance(value, tuple) else value)


class Rule:
    """The bound of a noise file and the smallest number of repeats."""

    def __init__(self, noise, minimum=MIN_REPEATS):
        if minimum < MIN_REPEATS:
            raise ValueError("the smallest number of repeats a point may stop at is %d, not %d" % (MIN_REPEATS, minimum))
        self.noise = noise
        self.minimum = minimum

    @classmethod
    def load(cls, path, minimum=MIN_REPEATS):
        """NoiseError when the file cannot be read as a noise bound, ValueError for a minimum below MIN_REPEATS."""
        return cls(nz.load(path), minimum)

    def bound(self, run):
        sweep, variant, value = point_of(run)
        return self.noise.bound(sweep, run["class"], variant, variant, value)[0]

    def judge(self, run, values):
        """The judgement of `values` (counted primary values) for the point of the planned run `run`."""
        return Judgement(values, self.bound(run), self.minimum)

    def judge_folders(self, run, folders):
        """The judgement of the run folders [(folder name, path)] of the repeats before `run` (a folder that is not there is simply not given)."""
        infos = [ag.read_run(run["sweep"], name, path, True) for name, path in folders]
        return self.judge(run, counted_values(infos))


# ------------------------------------------------------------------------------------------------- what holds for a finished item

def index(runs_dir, sweep):
    """{run stem (store.run_stem): info} of the complete runs under runs_dir/sweep. A complete folder was taken whatever its record says: a record that cannot be
    read does not count (`counted_values`), but it is not a missing repeat."""
    out = {}
    if not os.path.isdir(os.path.join(runs_dir, sweep)):
        return out
    for info in ag.read_sweep(runs_dir, sweep, True):
        if info["state"] == "complete":
            out[info["folder"].rsplit(".", 1)[0]] = info
    return out


class Points:
    """The planned runs of some sweeps under one runs folder, against the folders there: per point what was taken, what was not and why."""

    def __init__(self, rule, planned, runs_dir):
        self.rows = []      # one per point, in plan order: {"sweep", "variant", "value", "planned", "taken", "not_taken", "unjustified": [(repeat, Judgement)], "judgement"}
        indexes, points = {}, {}
        for run in planned:
            sweep = run["sweep"]
            if sweep not in indexes:
                indexes[sweep] = index(runs_dir, sweep)
            name = point_of(run)
            points.setdefault(name, []).append(run)
        for (sweep, variant, value), runs in points.items():
            have = indexes[sweep]
            taken, not_taken, unjustified, all_infos = [], [], [], []
            for run in sorted(runs, key=lambda r: r["repeat"]):
                k = run["repeat"]
                info = have.get(store.run_stem(run))
                if info is not None:
                    taken.append(k)
                    all_infos.append(info)
                    continue
                j = rule.judge(run, counted_values(all_infos))
                if j.settled:
                    not_taken.append(k)
                else:
                    unjustified.append((k, j))
            self.rows.append({"sweep": sweep, "variant": variant, "value": value, "planned": len(runs), "taken": taken, "not_taken": not_taken,
                              "unjustified": unjustified, "judgement": rule.judge(runs[0], counted_values(all_infos))})

    def problems(self):
        """One text per repeat that is missing without the rule accounting for it."""
        out = []
        for p in self.rows:
            for k, j in p["unjustified"]:
                out.append("%s %s value %s: repeat %d is not taken and the runs before it do not settle the point (%s)" % (p["sweep"], p["variant"], p["value"], k, j.text()))
        return out


def replay(rule, run, values):
    """How many of the repeats whose primary values are `values` (in repeat order; every one counted) the rule would take."""
    n = len(values)
    for k in range(1, n):
        if rule.judge(run, values[:k]).settled:
            return k
    return n


# ------------------------------------------------------------------------------------------------- what committed runs would have done

def committed(results_dir, sweep):
    """{(variant, value text): {repeat: primary value or None (the run does not count)}} of `results_dir`/<sweep>.runs.csv (tools/bench/report.py writes it); empty when
    there is no such file. A row counts as a run folder does (`counted_values`): complete, with the primary metric, a median's run, or iperf2 left out for nothing but its
    missing collectors and the power state."""
    path = os.path.join(results_dir, sweep + ".runs.csv")
    out = {}
    if not os.path.isfile(path):
        return out
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            if not row.get("repeat") or not row.get("variant"):
                continue
            counts = row["state"] == "complete" and row["kind"] == "used"
            if row["state"] == "complete" and row["kind"] == "excluded" and row["variant"].startswith("iperf"):
                counts = all(r.strip().startswith(("collector_missing", "power_state")) for r in row["reasons"].split("|") if r.strip())
            out.setdefault((row["variant"], row["value"]), {})[int(row["repeat"])] = row if counts else None
    return out


def expected_taken(rule, run, table):
    """Whether the planned run would be taken if the runs of its point went as the committed ones of `table` (`committed`) did: a point with no committed run takes
    every repeat."""
    have = table.get(point_of(run)[1:])
    if not have:
        return True
    metric = ag.PRIMARY[run["class"]]
    before = [float(have[k][metric]) for k in range(1, run["repeat"]) if have.get(k) is not None and have[k].get(metric)]
    return not rule.judge(run, before).settled
