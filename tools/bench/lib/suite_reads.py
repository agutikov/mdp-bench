"""Which planned runs the report reads, asked of the report's own consumers (no run is needed, no clock is read).

A planned run is *read* when some figure of the report can depend on it. For every class of planned run (directory of the data directory, sweep, variant) of the items
that are on by default (also those that need the owner's environment; not the items a known issue skips, which are never attempted) each consumer of that directory is
asked, with its own filter code, whether it takes the best run of that variant: complete, no flag but the power state and what such a run carries by construction (a
run of iperf2 has no collectors; a run of the original has no run record):

  runs            the tables (aggregate.py: the run enters a median in orientation mode) and every `[[derive]]` entry that lists the sweep, with its `--variants` list
                  and its reader's own predicate (READERS below; a reader of runs that is not registered there is an error, never a silent yes or no)
  noise/<take>    noise.py: a take is read through aggregate.py, so a run that enters no median enters no bound; a point of fewer than noise.MIN_REPEATS planned
                  repeats gives no spread and no median
  drift/<end>     the drift guard: one sweep and one variant (suite_report_flags.DRIFT_SWEEP, DRIFT_VARIANT)

`compare` reads the tables and the noise file a report wrote, never a run, so it adds no consumer. A class no consumer takes is `never read`: the manifest plans
none (tests/bench/test_suite_manifest.py), and an item that is off by default may.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
sys.path.insert(0, BENCH)
sys.path.insert(0, HERE)
import ceilings  # noqa: E402
import noise  # noqa: E402
import overload  # noqa: E402
import recovery  # noqa: E402
import scaling  # noqa: E402
from lib import aggregate as ag, suite_manifest as sm, suite_report_flags as flags  # noqa: E402


def best_run(variant, klass):
    """The best run of a variant, as aggregate.read_run would give it in orientation mode."""
    original, iperf = variant == "original", variant.startswith("iperf")
    carried = ["power_state"] + (["no_verdicts", "collector_missing"] if original else ["collector_missing"] if iperf else [])
    bench = {"variant": variant, "class": klass, "flags": [{"flag": f, "detail": ""} for f in carried], "orientation_only": True, "orientation_reasons": ["governor"],
             "quick": None, "eligible": False}
    record = None if original else {"verdicts": {"failed": []}}
    kind, reasons, orientation = ag.judge(bench, record, True)
    if original:  # aggregate.read_run: a run without a record is never in a median, and has no metrics
        kind, reasons = "excluded", reasons + ["no run record"]
    return {"state": "complete", "kind": kind, "reasons": reasons, "bench": bench, "orientation": orientation,
            "metrics": None if original else {m[0]: 1.0 for m in ag.METRICS}}


def in_a_median(info):
    return info["kind"] == "used"


# The predicate of each reader of the `[[derive]]` entries that reads runs: does it take this run? The reader's own function, not a copy of its rule.
READERS = {
    "tools/bench/report.py": in_a_median,
    "tools/bench/ceilings.py": ceilings.counts,
    "tools/bench/extras.py": ceilings.counts,           # "a run counts as in ceilings.py"
    "tools/bench/stalls.py": ceilings.counts,           # likewise
    "tools/bench/recovery.py": recovery.read,
    "tools/bench/scaling.py": scaling.read,
    "tools/bench/overload.py": overload.read,
    "tools/bench/unfinished.py": lambda info: True,     # it counts every run folder of the sweep and reads the failed ones
    "tools/bench/lib/suite_report.py": in_a_median,     # crossovers, hypotheses and flags read the medians; the drift guard is asked below
    "tools/bench/noise.py": in_a_median,
}
NO_RUNS = ("tools/profile/profile.py", "tools/profile/flamegraph.py")   # readers of the profile folders


class ReadsError(Exception):
    pass


def variants_of(args):
    """The `--variants` list of a derive entry's arguments, or None."""
    return args[args.index("--variants") + 1].split(",") if "--variants" in args else None


def consumers(m, where, sweep, variant, klass, repeats):
    """The names of what reads a run of `variant` of `sweep` in the directory `where` (`runs`, `noise/<take>`, `drift/<end>`) with `repeats` planned repeats a point."""
    info = best_run(variant, klass)
    out = []
    if where.startswith("noise/"):
        if in_a_median(info) and repeats >= noise.MIN_REPEATS:
            out.append("noise-bound")
        return out
    if where.startswith("drift/"):
        if sweep == flags.DRIFT_SWEEP and variant == flags.DRIFT_VARIANT and in_a_median(info):
            out.append("drift-guard")
        return out
    for d in m.derives:
        if sweep not in d.get("sweeps", []) and d.get("reader") != "tools/bench/report.py":
            continue
        reader = d.get("reader", "")
        if reader in NO_RUNS:
            continue
        if reader not in READERS:
            raise ReadsError("derive %s: reader %s has no predicate in tools/bench/lib/suite_reads.py: say which runs it takes" % (d.get("id"), reader))
        only = variants_of(d.get("args", []))
        if only is not None and variant not in only:
            continue
        if READERS[reader](info):
            out.append(d["id"])
    return out


def classes(m):
    """[{"item", "dir", "sweep", "variant", "runs", "repeats", "readers"}] of every class of planned run of the items that are on by default and never skipped."""
    out = []
    for item in m.items:
        if item["kind"] not in ("sweep", "drift") or item.get("skip") or item.get("switch"):
            continue
        for entry in item["runs"]:
            got = {}
            for run in sm.selected_runs(entry) or []:
                got.setdefault(run["variant"], []).append(run)
            for variant, runs in sorted(got.items()):
                where = entry.get("dir", "runs")
                repeats = len({r["repeat"] for r in runs})
                out.append({"item": item["id"], "dir": where, "sweep": entry["sweep"], "variant": variant, "runs": len(runs), "repeats": repeats,
                            "readers": consumers(m, where, entry["sweep"], variant, runs[0]["class"], repeats)})
    return out


def never_read(m):
    """The classes of planned runs of the default pass that nothing in the report reads."""
    return [c for c in classes(m) if not c["readers"]]


def problem_text(c):
    return "item %s: %d runs of %s of sweep %s in %s are read by nothing in the report: take them out of the selection or put the item off by default (switch)" % (
        c["item"], c["runs"], c["variant"], c["sweep"], c["dir"])
