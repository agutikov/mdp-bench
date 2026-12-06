"""`run.py SWEEP... --ab BUILD_A BUILD_B --runs-dir DIR`: two builds of the library's peer interleaved in one take.

Only the variant `unoptimized` of a sweep is taken (the library as measured; the baselines are one program on both
sides). Every (point, repeat) is run on both builds back to back; which goes first flips with the repeat plus the number of
the point, so for one point repeat 1 is `ab`, repeat 2 `ba`, ...: a drift that is linear in time cancels within the pairs.
A calibration of an offered load is taken on A and used for both, so both sides are offered the same load. All repeats are
taken.

    DIR/a/<sweep>/<run-id>/, DIR/b/<sweep>/<run-id>/    the runner's run folders (lib/runner.py)
    DIR/ab.json                                         the sides, and per invocation (a take) the host state before and
                                                        after it and the pairs it ran with their order

A pair is skipped when both its runs are complete, and taken again as a pair when either is not. `report.py --ab DIR`
reads it (lib/ab_report.py).
"""
import copy
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(BENCH, "..", ".."))
for _p in (BENCH, os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "collect")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import fingerprint  # noqa: E402
import plan as planner  # noqa: E402
from lib import hostenv, procs, runner, sides, store  # noqa: E402

SCHEMA = 1
FILE = "ab.json"
VARIANT = "unoptimized"
NAMES = ("a", "b")


class AbError(Exception):
    pass


def order_of(point, repeat):
    """Which side goes first in a pair: `point` is the number of the point in the sweep, from 0; `repeat` counts from 1."""
    return "ab" if (point + repeat) % 2 == 1 else "ba"


def plan_pairs(sweep, runs):
    """[(run, order)] of the selected runs of the library's variant, in the order of the plan."""
    values = []
    for r in planner.expand(sweep):
        v = json.dumps(list(r["vary"].values())[0], sort_keys=True)
        if v not in values:
            values.append(v)
    return [(r, order_of(values.index(json.dumps(list(r["vary"].values())[0], sort_keys=True)), r["repeat"]))
            for r in runs if r["variant"] == VARIANT]


def host_state(cpus):
    p = hostenv.power_state(cpus)
    return {"ac_online": p["ac_online"], "platform_profile": p["platform_profile"], "governor": p["governor"],
            "orientation_only": p["orientation_only"], "reasons": p["reasons"], "load_average": hostenv.load_average()}


def load(directory):
    """The document of an A/B directory; AbError when it is not one."""
    path = os.path.join(directory, FILE)
    try:
        with open(path, encoding="utf8") as f:
            doc = json.load(f)
    except OSError as e:
        raise AbError("%s: %s" % (path, e.strerror))
    except ValueError as e:
        raise AbError("%s: not JSON (%s)" % (path, e))
    try:
        if doc["schema"] != SCHEMA:
            raise AbError("%s: schema %r is not %d" % (path, doc["schema"], SCHEMA))
        for n in NAMES:
            doc[n]["mdp"], doc[n]["bench"], doc[n]["dirty"], doc[n]["address"]
        for take in doc["takes"]:
            take["state_before"]["orientation_only"]
            for p in take["pairs"]:
                p["sweep"], p["value"], p["repeat"], p["order"], p["a"], p["b"]
    except (KeyError, TypeError) as e:
        raise AbError("%s: not shaped as an A/B take (%s: %s)" % (path, type(e).__name__, e))
    return doc


def save(directory, doc):
    os.makedirs(directory, exist_ok=True)
    tmp = os.path.join(directory, FILE + ".tmp")
    with open(tmp, "w", encoding="utf8") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    os.replace(tmp, os.path.join(directory, FILE))


def open_document(directory, both):
    """The directory's document, a new one when there is none; AbError when it holds another pair of builds."""
    ids = {n: s.identity(n) for n, s in zip(NAMES, both)}
    if not os.path.exists(os.path.join(directory, FILE)):
        return dict(ids, schema=SCHEMA, takes=[])
    doc = load(directory)
    for n in NAMES:
        if doc[n]["address"] != ids[n]["address"]:
            raise AbError("%s holds another pair of builds: side %s was %s, now %s (use a directory of its own)" % (
                directory, n, sides.describe(doc[n]), sides.describe(ids[n])))
    return doc


def runners_of(args, both, name, load_sweep):
    out = []
    for n, side in zip(NAMES, both):
        a = copy.copy(args)
        a.side, a.runs_dir = side, os.path.join(args.runs_dir, n)
        r = runner.Runner(a, load_sweep(name))
        r.apply_quick()
        out.append(r)
    first, second = out

    def calibrate(run):
        first.cpu_text = second.cpu_text  # taken on A, wherever the pair starts
        return first.calibrate(run)
    second.calibrate = calibrate
    return out


def take(args, load_sweep, banner):
    """Runs the pairs of args.sweeps; the exit status of run.py."""
    try:
        both = [sides.Side(d) for d in args.ab]
        if not args.no_build and not args.dry_run:
            for s in both:
                s.build()
        doc = open_document(args.runs_dir, both)
    except (sides.SideError, AbError) as e:
        print("run.py: --ab: %s" % e, file=sys.stderr)
        return 2
    head = ["A/B: A %s" % sides.describe(doc["a"]), "     B %s" % sides.describe(doc["b"]), "pairs of the variant %s, interleaved; runs in %s" % (VARIANT, args.runs_dir)]
    if args.quick or args.smoke:
        head.append("%s override: recorded in every run; never a result" % ("SMOKE" if args.smoke else "QUICK"))
    plans = []
    for name in args.sweeps:
        rs = runners_of(args, both, name, load_sweep)
        pairs = plan_pairs(rs[0].sweep, rs[0].runs())
        if not pairs:
            print("run.py: --ab: sweep %s has no selected run of the variant %s" % (rs[0].sweep.name, VARIANT), file=sys.stderr)
            return 2
        plans.append((rs, pairs))
    cpus = hostenv.parse_cpulist(args.cpus) if args.cpus else (hostenv.choose_cpus(plans[0][1][0][0]["cpu_budget"], plans[0][0][0].allowed)[0] or [])
    before = host_state(cpus)
    if before["orientation_only"]:
        head += ["ORIENTATION ONLY: " + "; ".join(before["reasons"]), "the numbers of these runs are not results"]
    banner(head)
    if args.dry_run:
        for rs, pairs in plans:
            for i, (run, order) in enumerate(pairs, 1):
                print("[%d/%d] %s %s=%s r%d order %s: a/%s b/%s" % (i, len(pairs), run["sweep"], *list(run["vary"].items())[0], run["repeat"], order,
                                                                   rs[0].rid(run), rs[1].rid(run)))
        return 0
    home = [(ROOT, "<repo>"), (os.path.expanduser("~"), "~")]
    this = {"command": fingerprint.scrub(list(args.argv), home), "tools": runner.checkout_state(ROOT)["address"], "state_before": before,
            "state_after": None, "pairs": []}
    doc["takes"].append(this)
    save(args.runs_dir, doc)
    procs.install_signal_handlers(lambda signal_name: (_ for _ in ()).throw(runner.Interrupted(signal_name)))
    counts = {}
    allowed = plans[0][0][0].allowed
    try:
        for rs, pairs in plans:
            for i, (run, order) in enumerate(pairs, 1):
                ids = {n: r.rid(run) for n, r in zip(NAMES, rs)}
                complete = all(store.state_of(store.run_dir(r.runs_dir, r.sweep.name, ids[n])) == "complete" for n, r in zip(NAMES, rs))
                if complete and not args.force:
                    print("[%d/%d] %s r%d: pair skipped, already complete" % (i, len(pairs), run["sweep"], run["repeat"]))
                    counts["skipped"] = counts.get("skipped", 0) + 2
                    continue
                for n in order:
                    r = rs[NAMES.index(n)]
                    r.a.force = True  # both sides of a pair are taken together
                    print("side %s:" % n, end=" ", flush=True)
                    res = r.process_run(dict(run), i, len(pairs))
                    counts[res] = counts.get(res, 0) + 1
                    os.sched_setaffinity(0, allowed)
                this["pairs"].append({"sweep": run["sweep"], "value": list(run["vary"].values())[0], "repeat": run["repeat"], "order": order,
                                      "a": ids["a"], "b": ids["b"]})
                save(args.runs_dir, doc)
    except runner.Interrupted as e:
        print("interrupted by %s: children killed, the run is marked incomplete" % e)
        counts["interrupted"] = 1
    finally:
        procs.kill_all()
        os.sched_setaffinity(0, allowed)
        this["state_after"] = host_state(cpus)
        save(args.runs_dir, doc)
    print("A/B: %s" % ", ".join("%d %s" % (n, k) for k, n in sorted(counts.items())))
    seen = sorted({o for rs, _p in plans for r in rs for o in r.orientation_seen})
    if seen:
        banner(["ORIENTATION ONLY: " + "; ".join(seen), "not results"])
    if counts.get("interrupted"):
        return 130
    if counts.get("failed"):
        return 1
    return 3 if counts.get("refused") else 0
