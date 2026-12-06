#!/usr/bin/env python3
"""suite_cost.py: what a run of the suite costs besides its load window, and the bound of a pass that follows from it.

  suite_cost.py measure [--check] [--points] DIR...    per-run cost of the run folders under DIR (a suite data directory, its `runs/`, or any folder of runs): the wall time of
                                            a run less its load window, by kind of run, from the files the runner wrote (no process, no clock read: the modification times of
                                            `status.json` of the runs of a sweep folder, in the order they ended). `--check` fails when `[cost] run_overhead_s` or
                                            `calibration_overhead_s` of the manifest is below what was measured (the 90th percentile of the complete runs). `--points` adds a line for each point of each sweep
                                            folder: its runs and their median cost beyond the window, to set two directories of the same points side by side
  suite_cost.py reads               every class of planned run of the pass (item, directory, sweep, variant) with what of the report reads it, from the report's own
                                            readers (lib/suite_reads.py); exit 1 when some class is read by nothing
  suite_cost.py replay                      the rule that stops a point early (lib/settle.py) applied to the committed runs (`results/<sweep>.runs.csv`, repeats in order),
                                            per sweep: the runs the pass plans, the runs expected to be taken, the points that take every repeat without getting within
                                            their bound, and the largest difference between the median of the runs kept and the median of all committed runs of a point
  suite_cost.py profile [--scale quick|full] [--check] JOB...
                                            the wall seconds of the takes of each job as the suite's commands make them, into a scratch folder: at the quick scale (default) the one
                                            take with the short windows (`--smoke`), what the manifest's `quick = { seconds = N }` must be at least; at the full scale one take of
                                            each form the job's items make (`take_s = { full, short }`). `all` names every job of the manifest. The programs must be built (or
                                            `--peer`): a build is not part of a take. The host's power state is not judged here: the time of the take is, not its numbers
  suite_cost.py bound [--scale full|quick] [--jobs N] [--ready all] [--no-build]   (--jobs: default 1; at the quick scale the host's default, as `plan` takes it)
                                            the bound of a pass from the manifest (`plan` prints the same lines): per item its runs and seconds, the total, the bound
                                            with lanes; `--ready all` counts the items that need the owner's environment as run (the whole suite on a host where it is up)

Where the overhead goes (the runner, tools/bench/lib/runner.py): before the window, the reading of the neighbours (`--noise-seconds`, 0.5 s) and the start of the processes; after
it, the processes' drain and exit, the collectors' last read, the fingerprint and the building and checking of the run record, and the environment's checks again. The
first is a constant of the runner, the rest grows with the size of the record (the series of the run), so a short window costs the same as a long one: this is why a quick
pass is bounded by the number of its runs and not by its windows.
"""
import argparse
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lib import aggregate as ag, settle, suite_budget, suite_manifest as sm, suite_reads, suite_schedule  # noqa: E402


def read(path):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def sweep_folders(top):
    """The folders that hold run folders: a run folder has status.json and plan.json; its parent is the sweep folder."""
    found = set()
    for dp, _dn, fn in os.walk(top):
        if "status.json" in fn and "plan.json" in fn and "_calibration" not in dp.split(os.sep):
            found.add(os.path.dirname(dp))
    return sorted(found)


SETUP_S = 0.1   # what the runner does before it writes plan.json (the environment's checks, the CPU choice): the gap between two runs, 0.04 to 0.05 s at the median


def measure(tops):
    """[(group, window_s, overhead_s, processes, point)] of every complete run: its own span (`plan.json`, written when the run's work begins, to `status.json`, written
    when it ends) less its window, plus what comes before `plan.json`. Runs with a shim (the plan's tail) or a restart driver (the peer is down) are left out; a group is
    `plain` or `calibrated` (a run at an offered load: the first of its point and variant takes a closed-loop run first, and its span holds it); `point` names the sweep
    folder and the run without its repeat."""
    rows = []
    for top in tops:
        for sf in sweep_folders(top):
            for name in os.listdir(sf):
                d = os.path.join(sf, name)
                st, plan = read(os.path.join(d, "status.json")), read(os.path.join(d, "plan.json"))
                if st is None or plan is None or st["state"] != "complete":
                    continue
                kinds = {x["kind"] for x in plan.get("drivers", [])}
                if "restart" in kinds or any(x["name"] == "shim" for x in plan.get("processes", [])):
                    continue
                span = os.stat(os.path.join(d, "status.json")).st_mtime - os.stat(os.path.join(d, "plan.json")).st_mtime
                rows.append(("calibrated" if "calibrate" in kinds else "plain", plan["duration_s"], span + SETUP_S - plan["duration_s"], len(plan.get("processes", [])),
                             (sf, name.rsplit(".", 2)[0])))
    return rows


def by_point(rows):
    """One line for each point of each sweep folder of `measure`'s rows: its runs and the median of their cost beyond the window."""
    points = {}
    for r in rows:
        points.setdefault(r[4], []).append(r[2])
    return ["%-30s %-48s %3d runs, beyond the window median %.2f s" % (os.path.basename(sf), name, len(v), statistics.median(v)) for (sf, name), v in sorted(points.items())]


def calibrations(rows, plain_median):
    """[(window, seconds)] of the calibrations: what a run that took one (longer beyond its window than the window itself) costs beyond that window and beyond what the
    other repeats of its point cost (an overloaded point drains long in every repeat); a point with no other repeat is held to the median of the plain runs."""
    cal = [r for r in rows if r[0] == "calibrated"]
    others = {}
    for r in cal:
        if r[2] <= r[1]:
            others.setdefault(r[4], []).append(r[2])
    return [(r[1], r[2] - r[1] - (statistics.median(others[r[4]]) if r[4] in others else plain_median)) for r in cal if r[2] > r[1]]


def pct(values, p):
    v = sorted(values)
    return v[min(len(v) - 1, int(p * len(v)))]


def cmd_measure(a):
    rows = measure(a.dirs)
    if not rows:
        print("suite_cost: no run folder with a complete predecessor under %s" % ", ".join(a.dirs), file=sys.stderr)
        return 2
    m = sm.load()
    status = 0
    if a.points:
        for line in by_point(rows):
            print(line)
    plain = [r[2] for r in rows if r[0] == "plain"]
    by_n = {}
    for r in rows:
        if r[0] == "plain":
            by_n.setdefault(r[3], []).append(r[2])
    for n in sorted(by_n):
        print("plain runs of %2d processes: %5d runs, beyond the window median %.2f s, 90th percentile %.2f s, largest %.2f s;  manifest bound %.2f s%s" % (
            n, len(by_n[n]), statistics.median(by_n[n]), pct(by_n[n], 0.9), max(by_n[n]), suite_budget.run_overhead(m, n),
            "" if suite_budget.run_overhead(m, n) >= pct(by_n[n], 0.9) else "  BELOW the 90th percentile"))
        if a.check and suite_budget.run_overhead(m, n) < pct(by_n[n], 0.9) and len(by_n[n]) >= 5:
            status = 1
    report = [] if by_n else [("plain", "run_overhead_s", plain)]
    cal = calibrations(rows, statistics.median(plain or [m.cost["run_overhead_s"]]))
    if cal:
        report.append(("calibrated", "calibration_overhead_s", [s for _, s in cal]))
    for group, key, over in report:
        if not over:
            continue
        p90 = pct(over, 0.9)
        windows = sorted({r[1] for r in rows if r[0] == group})
        print("%-10s %5d runs (windows %s s): beyond the window median %.2f s, 90th percentile %.2f s, largest %.2f s;  manifest %s = %g s%s" % (
            group, len(over), ", ".join("%g" % w for w in windows), statistics.median(over), p90, max(over), key, m.cost[key],
            "" if m.cost[key] >= p90 else "  BELOW the 90th percentile"))
        if a.check and m.cost[key] < p90:
            status = 1
    return status


def cmd_bound(a):
    m = sm.load()
    state = {"ready": {n: True for s in m.root_steps for n in [s["id"]]} if a.ready == "all" else {}, "ac": True, "profile": "performance", "governor": "performance"}
    state["ready"].update({"perf": True})
    items = [i for i in m.items if sm.item_status(m, i, state, "full", None, (), (), a.scale)[0] == sm.RAN]
    per, total = suite_budget.sequential(m, items, None, a.scale)
    eper = suite_budget.sequential(m, items, None, a.scale, suite_budget.Expected(m))[0] if a.scale == "full" else None
    print("%-40s %6s %10s%s" % ("item", "runs", "seconds", "  expected runs  seconds" if eper else ""))
    for i in items:
        s, n = per[i["id"]]
        print("%-40s %6d %10.0f%s" % (i["id"], n, s or 0, "  %13d %8.0f" % (eper[i["id"]][1], eper[i["id"]][0] or 0) if eper else ""))
    pool, reserved = suite_schedule.host_cores() if a.scale == "quick" or (a.jobs or 1) > 1 else (None, None)
    jobs = a.jobs if a.jobs is not None else (suite_schedule.default_jobs(pool) if a.scale == "quick" else 1)   # the quick scale's default, as `plan` takes it
    autos = suite_budget.auto_seconds(m, items, a.scale)
    if autos[0]:
        print("%-40s %6d %10.0f" % ("(auto- profile jobs, at most %d)" % autos[0], 0, autos[1]))
    print("\n| the pass taken apart | upper bound | %s" % ("expected |\n| --- | --- | --- |" if eper else "|\n| --- | --- |"))
    upper = suite_budget.taken_apart(m, items, None, a.scale)
    expect = suite_budget.taken_apart(m, items, None, a.scale, suite_budget.Expected(m)) if eper else None
    for i, (name, s) in enumerate(upper):
        print("| %s | %s |%s" % (name, suite_budget.minutes(s), " %s |" % suite_budget.minutes(expect[i][1]) if expect else ""))
    print()
    for line in suite_budget.lines(m, items, None, a.scale, jobs, pool, reserved, not a.no_build):
        print(line)
    return 0


def cmd_reads(a):
    m = sm.load()
    rows = suite_reads.classes(m)
    print("| item | directory | sweep | variant | runs | read by |")
    print("| --- | --- | --- | --- | --- | --- |")
    for c in rows:
        print("| %s | %s | %s | %s | %d | %s |" % (c["item"], c["dir"], c["sweep"], c["variant"], c["runs"], ", ".join(c["readers"]) or "NOTHING"))
    bad = [c for c in rows if not c["readers"]]
    print("\n%d classes of planned runs, %d runs; read by nothing: %d" % (len(rows), sum(c["runs"] for c in rows), len(bad)))
    for c in bad:
        print(suite_reads.problem_text(c))
    return 1 if bad else 0


def replay(m, results):
    """{sweep: {"points", "committed", "planned", "expected", "never", "diff", "at", "beyond"}} of the entries of the pass whose points may stop (see the module's text)."""
    rule = suite_budget.Expected(m, results).rule
    out = {}
    for item in m.items:
        if item.get("skip") or item.get("switch"):
            continue
        for entry in item["runs"] if item["kind"] == "sweep" else []:
            if not sm.settles(item, entry):
                continue
            table = settle.committed(results, entry["sweep"])
            points = {}
            for run in sm.selected_runs(entry) or []:
                points.setdefault(settle.point_of(run), []).append(run)
            row = out.setdefault(entry["sweep"], {"points": 0, "committed": 0, "planned": 0, "expected": 0, "never": 0, "diff": None, "at": "", "beyond": 0})
            for name, runs in points.items():
                runs = sorted(runs, key=lambda r: r["repeat"])
                taken = [r["repeat"] for r in runs if settle.expected_taken(rule, r, table)]
                row["points"] += 1
                row["planned"] += len(runs)
                row["expected"] += len(taken)
                have = table.get(name[1:], {})
                metric = ag.PRIMARY[runs[0]["class"]]
                values = {r["repeat"]: float(have[r["repeat"]][metric]) for r in runs if have.get(r["repeat"]) is not None and have[r["repeat"]].get(metric)}
                if not values:
                    continue
                row["committed"] += 1
                if len(taken) == len(runs) and not rule.judge(runs[0], list(values.values())).settled:
                    row["never"] += 1
                kept = [values[k] for k in taken if k in values]
                whole = statistics.median(values.values())
                if kept and whole:
                    d = abs(statistics.median(kept) / whole - 1) * 100
                    if row["diff"] is None or d > row["diff"]:
                        row["diff"], row["at"] = d, "%s %s" % name[1:]
                    if d > rule.bound(runs[0]):
                        row["beyond"] += 1
    return out


def cmd_replay(a):
    m = sm.load()
    got = replay(m, a.results)
    print("| sweep | points | with committed runs | planned runs | expected runs | take every repeat, not within | largest median difference % | at |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for name in sorted(got):
        r = got[name]
        print("| %s | %d | %d | %d | %d | %d | %s | %s |" % (name, r["points"], r["committed"], r["planned"], r["expected"], r["never"],
                                                           "-" if r["diff"] is None else "%.2f" % r["diff"], r["at"] or "-"))
    total = {k: sum(r[k] for r in got.values()) for k in ("points", "committed", "planned", "expected", "never", "beyond")}
    diffs = [r["diff"] for r in got.values() if r["diff"] is not None]
    print("\n%d points (%d with committed runs), %d planned runs, %d expected; %d points take every repeat without getting within their bound; largest median difference %s, "
          "points whose difference exceeds their bound: %d" % (total["points"], total["committed"], total["planned"], total["expected"], total["never"],
                                                             "-" if not diffs else "%.2f %%" % max(diffs), total["beyond"]))
    return 0


def take_commands(m, job, scale):
    """[(item id, form, argv without the output folder, the manifest's seconds or None)] of the takes of a job to time."""
    items = [i for i in m.items if i["kind"] == "profile" and i["job"] == job]
    base = [sys.executable, os.path.join(HERE, "..", "profile", "profile.py"), "run", job, "--ignore-power", "--force"]
    if scale == "quick":
        item = next((i for i in items if "quick" in i), items[0] if items else None)
        return [(item["id"], "quick", base + ["--smoke"], item.get("quick", {}).get("seconds"))] if item else []
    out = []
    for item in items:
        for form in sm.take_forms(item):
            argv = base + (sm.SHORT_TAKE.split() if form == "short" else []) + (["--cpus", item["cpus"]] if item.get("cpus") else [])
            out.append((item["id"], form, argv, item.get("take_s", {}).get(form)))
    return out


def cmd_profile(a):
    import shutil
    import subprocess
    import tempfile
    import time
    m = sm.load()
    status = 0
    jobs = a.jobs
    if jobs == ["all"]:
        jobs = list(dict.fromkeys(i["job"] for i in m.items if i["kind"] == "profile" and (a.scale == "full" or "quick" in i)))
    for job in jobs:
        takes = take_commands(m, job, a.scale)
        if not takes:
            print("%s: no profile item of the manifest takes this job" % job, file=sys.stderr)
            status = 1
        for ident, form, argv, have in takes:
            out = tempfile.mkdtemp(prefix="suite_cost_profile_", dir=a.out)
            argv = argv + ["--out", os.path.join(out, "job")] + (["--peer", os.path.abspath(a.peer)] if a.peer else [])
            t0 = time.monotonic()
            r = subprocess.run(argv, capture_output=True, text=True)
            took = time.monotonic() - t0
            shutil.rmtree(out, ignore_errors=True)
            print("%-44s %-5s exit %d, %6.1f s;  manifest %s%s" % (ident, form, r.returncode, took, have, "" if have is None or have >= took else "  BELOW"), flush=True)
            if r.returncode != 0:
                print("  " + "\n  ".join((r.stderr + r.stdout).strip().splitlines()[-6:]), flush=True)
            if r.returncode != 0 or (a.check and have is not None and have < took):
                status = 1
    return status


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog="\n".join(__doc__.split("\n")[2:]))
    sub = ap.add_subparsers(dest="cmd", required=True)
    me = sub.add_parser("measure")
    me.add_argument("dirs", nargs="+")
    me.add_argument("--check", action="store_true")
    me.add_argument("--points", action="store_true")
    pr = sub.add_parser("profile")
    pr.add_argument("jobs", nargs="+")
    pr.add_argument("--scale", choices=sm.SCALES, default="quick")
    pr.add_argument("--peer", help="the mdp_peer to profile (default: what profile.py builds)")
    pr.add_argument("--out", help="where the scratch folders of the takes are made (default: the system's temporary directory; the raw files of a full take may be large)")
    pr.add_argument("--check", action="store_true")
    sub.add_parser("reads")
    rp = sub.add_parser("replay")
    rp.add_argument("--results", default=suite_budget.RESULTS, help="the directory of the committed runs (default %(default)s)")
    bo = sub.add_parser("bound")
    bo.add_argument("--scale", choices=sm.SCALES, default="full")
    bo.add_argument("--jobs", type=int, default=None)
    bo.add_argument("--ready", choices=("none", "all"), default="none")
    bo.add_argument("--no-build", action="store_true", help="the programs are given: an item that runs the original does not build it, so it may run in a lane")
    a = ap.parse_args(argv)
    return {"measure": cmd_measure, "reads": cmd_reads, "replay": cmd_replay, "profile": cmd_profile, "bound": cmd_bound}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
