#!/usr/bin/env python3
"""chain.py: points of the quick set on several builds, interleaved in one take.

  chain.py take --out DIR [--rounds N] --set FILE[:ID,ID,...] [--set ...] [--skip NAME:ID,ID,...] NAME=BUILD ...
  chain.py summary DIR [--out FILE]
  chain.py again SUMMARY... [--rounds N] [--runs DIR]

`run_benchmarks.sh quick` compares two builds. This takes any number (one build after another, a build at several settings of its
keys): every round runs every point of the sets on every build, one build after the other, the order of the builds turned by one place
at each point and reversed in every second round, so that a drift of the host falls on every build alike. A BUILD is a build folder of
tools/builds.py (`make`, `config`); the runs are the quick runner's own (the point's window, its collectors, its record), in
DIR/NAME/<sweep>/<run>. A run that is complete is not taken again, so an interrupted take is continued by the same command. `--skip`
names points a build cannot run (its peer lacks a parameter). A run on which mains power is offline before it is not started: the take
stops and says so.

`summary` writes one JSON file of a take: the builds, the points, the host state of every invocation, and for every run the rate, the
CPU per unit, the round-trip percentiles, the peak resident memory of all processes added, and whether the run counts (with the reason
when it does not: a run left out is listed, not dropped). Orientation only: short windows, one repeat a round.

`again` takes a summary's take once more and writes the summary back: every build of it is made at the recorded revisions of mdp and
of this tree, with the recorded Meson options and library keys (tools/builds.py, under build/sides/again-*; a folder already there is
used as it is), and the recorded `take` commands are run into a new folder under DIR (default runs/again). A build made with a
preloaded library is not made again: the summary does not say where the library is.
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for _p in (HERE, os.path.join(ROOT, "tools"), os.path.join(ROOT, "tools", "collect")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import builds  # noqa: E402
import fingerprint  # noqa: E402
import run as run_tool  # noqa: E402
from lib import ab, aggregate as ag, hostenv, procs, quickset, runner, sides, store  # noqa: E402

SCHEMA = 1
FILE = "chain.json"
METRICS = ("messages_per_s", "payload_gbytes_per_s", "cpu_ns_per_unit", "rtt_p50_us", "rtt_p99_us", "rtt_p999_us")


class ChainError(Exception):
    pass


def points_of(sets):
    """[(set file, Point)] of the `FILE[:ID,...]` arguments, in their order; a point named twice is an error."""
    out, seen = [], set()
    for given in sets:
        path, _, ids = given.partition(":")
        _, points = quickset.load_set(path)
        wanted = [x for x in ids.split(",") if x]
        unknown = [x for x in wanted if x not in [p.id for p in points]]
        if unknown:
            raise ChainError("%s: no such point: %s" % (path, ", ".join(unknown)))
        for p in quickset.pass_of(points, wanted):
            if p.id in seen:
                raise ChainError("point %s is in two sets" % p.id)
            seen.add(p.id)
            out.append((path, p))
    return out


def order_of(names, rnd, index):
    """The builds in the order they run at point number `index` (from 0) of round `rnd` (from 1)."""
    n = len(names)
    turned = [names[(i + index + rnd - 1) % n] for i in range(n)]
    return turned if rnd % 2 else turned[::-1]


def read(directory):
    with open(os.path.join(directory, FILE), encoding="utf8") as f:
        doc = json.load(f)
    if doc.get("schema") != SCHEMA:
        raise ChainError("%s: not a take of chain.py" % directory)
    return doc


def save(directory, doc):
    os.makedirs(directory, exist_ok=True)
    tmp = os.path.join(directory, FILE + ".tmp")
    with open(tmp, "w", encoding="utf8") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    os.replace(tmp, os.path.join(directory, FILE))


def take(args):
    named = []
    for given in args.builds:
        name, eq, folder = given.partition("=")
        if not eq or not name or name in [n for n, _ in named]:
            raise ChainError("a build is NAME=FOLDER with a name of its own: %s" % given)
        named.append((name, sides.Side(os.path.abspath(folder))))
    points = points_of(args.set)
    skip = {}
    for given in args.skip:
        name, _, ids = given.partition(":")
        if name not in [n for n, _ in named]:
            raise ChainError("--skip: no build %s" % name)
        skip.setdefault(name, set()).update(ids.split(","))
    out = os.path.abspath(args.out)
    base = run_tool.parser().parse_args([])
    base.no_build, base.cpus, base.target = True, None, []
    runners = {}
    for i, (_, p) in enumerate(points):
        for name, side in named:
            if p.id not in skip.get(name, ()):
                r = quickset.runner_of(base, side, p, args.rounds, run_tool.load_sweep, os.path.join(out, name))
                runners[(name, i)] = (r, {run["repeat"]: run for run in r.runs() if run["variant"] == quickset.VARIANT})
    identity = {name: side.identity(name) for name, side in named}
    if os.path.exists(os.path.join(out, FILE)):
        doc = read(out)
        for name, said in identity.items():
            if name in doc["sides"] and doc["sides"][name]["address"] != said["address"]:
                raise ChainError("%s holds another build under the name %s" % (out, name))
    else:
        doc = {"schema": SCHEMA, "sides": {}, "order": [], "points": [], "takes": [], "folders": {}}
    doc["sides"].update(identity)
    doc["order"] += [n for n, _ in named if n not in doc["order"]]
    known = [p["id"] for p in doc["points"]]
    doc["points"] += [{"id": p.id, "set": os.path.basename(s), "sweep": p.sweep, "what": p.what, "latency": p.latency} for s, p in points if p.id not in known]
    cpus = hostenv.choose_cpus(2, set(os.sched_getaffinity(0)))[0] or []
    this = {"command": fingerprint.scrub(["chain.py"] + sys.argv[1:], [(ROOT, "<repo>"), (os.path.expanduser("~"), "~")]),
            "state_before": ab.host_state(cpus), "state_after": None}
    doc["takes"].append(this)
    save(out, doc)
    procs.install_signal_handlers(lambda signal_name: (_ for _ in ()).throw(runner.Interrupted(signal_name)))
    allowed = set(os.sched_getaffinity(0))
    names = [n for n, _ in named]
    failed = 0
    try:
        for rnd in range(1, args.rounds + 1):
            for i, (_, p) in enumerate(points):
                for name in order_of(names, rnd, i):
                    if (name, i) not in runners:
                        continue
                    r, plans = runners[(name, i)]
                    folder = store.run_dir(r.runs_dir, p.sweep, r.rid(plans[rnd]))
                    doc["folders"].setdefault(name, {}).setdefault(p.id, {})[str(rnd)] = os.path.basename(folder)
                    if store.state_of(folder) == "complete":
                        continue
                    if hostenv.power_state(cpus)["ac_online"] is False:
                        raise ChainError("mains power is offline: the take stops here (continue it with the same command)")
                    time.sleep(args.rest)
                    r.a.force = True
                    print("round %d %-18s %-16s" % (rnd, p.id, name), end=" ", flush=True)
                    failed += r.process_run(dict(plans[rnd]), i + 1, len(points)) == "failed"
                    os.sched_setaffinity(0, allowed)
    finally:
        procs.kill_all()
        os.sched_setaffinity(0, allowed)
        this["state_after"] = ab.host_state(cpus)
        save(out, doc)
    print("chain: %d runs failed" % failed)
    return 0


def peak_memory(folder):
    """The peak resident memory of every process of a run, added; None when the record lacks it."""
    try:
        with open(os.path.join(folder, "run.json"), encoding="utf8") as f:
            peers = json.load(f)["peers"]
        return sum(p["collectors"]["process"]["rss_peak_bytes"] for p in peers)
    except (OSError, ValueError, KeyError, TypeError):
        return None


def summary_of(directory):
    doc = read(directory)
    rows = []
    for name in doc["order"]:
        for p in doc["points"]:
            for rnd, folder in sorted(doc["folders"].get(name, {}).get(p["id"], {}).items(), key=lambda x: int(x[0])):
                path = os.path.join(directory, name, p["sweep"], folder)
                if not os.path.isdir(path):
                    continue
                r = ag.read_run(p["sweep"], folder, path, True)
                row = {"side": name, "point": p["id"], "round": int(rnd), "counted": r["kind"] == "used"}
                if r["kind"] != "used":
                    row["reasons"] = r["reasons"]
                if r["metrics"]:
                    p.setdefault("class", r["bench"]["class"])
                    for m in METRICS:
                        v = r["metrics"].get(m)
                        row[m] = round(v, 4) if isinstance(v, float) else v
                    row["rss_peak_bytes"] = peak_memory(path)
                rows.append(row)
    rows.sort(key=lambda x: (x["point"], x["round"] or 0, x["side"]))
    return {"schema": SCHEMA, "sides": doc["sides"], "order": doc["order"], "points": doc["points"], "takes": doc["takes"], "runs": rows}


def summary(args):
    out = summary_of(os.path.abspath(args.directory))
    text = json.dumps(out, indent=1) + "\n"
    if args.out:
        with open(args.out, "w", encoding="utf8") as f:
            f.write(text)
    else:
        print(text, end="")
    left = [r for r in out["runs"] if not r["counted"]]
    print("chain: %d runs, %d left out" % (len(out["runs"]), len(left)), file=sys.stderr)
    return 0


def build_name(side):
    """The folder under build/sides of a recorded build: its revisions, and what else it was made with."""
    made = side.get("made_with") or {}
    name = "again-%s-%s" % (side["mdp"][:10], (side["bench"] or "own")[:10])
    if made:
        name += "-" + hashlib.sha1(json.dumps(made, sort_keys=True).encode()).hexdigest()[:8]
    return name


def build_of(side, make=None, config=None, root=builds.DEFAULT_ROOT):
    """The build folder of a recorded build, made when it is not there."""
    make, config = make or builds.make, config or builds.config
    made = dict(side.get("made_with") or {})
    if side.get("dirty"):
        raise ChainError("%s was taken from a tree with changes: it cannot be made again" % side["name"])
    keys = made.pop("config", None)
    options = {k: made.pop(k, []) for k in ("mdp_options", "bench_options")}
    if made:
        raise ChainError("%s was made with %s, which cannot be made again" % (side["name"], ", ".join(sorted(made))))
    plain = dict(side, made_with={k: v for k, v in options.items() if v})
    build = make(build_name(plain), side["mdp"], side["bench"], root=root, mdp_options=options["mdp_options"],
                 bench_options=options["bench_options"])
    if keys is None:
        return build
    name = build_name(side)
    there = os.path.join(root, name, "bench-release")
    return there if os.path.isdir(there) else config(name, build, keys, root=root)


def take_command(recorded, out, folders, rounds=None):
    """The arguments of `take` that a recorded command stands for, with this take's folder, builds and number of rounds."""
    if recorded[1:2] != ["take"]:
        raise ChainError("not a recorded take: %s" % " ".join(recorded[:3]))
    argv, rest = ["take"], iter(recorded[2:])
    for a in rest:
        if a == "--out":
            next(rest)
            argv += ["--out", out]
        elif a == "--rounds":
            n = next(rest)
            argv += ["--rounds", str(rounds or n)]
        elif a in ("--set", "--skip", "--rest"):
            v = next(rest)
            if a == "--set":
                # a path under this tree is recorded relative to it or with "<repo>" in its place
                v = v.replace("<repo>/", "", 1)
                v = v if os.path.isabs(v) else os.path.join(ROOT, v)
            argv += [a, v]
        else:
            name = a.partition("=")[0]
            if name not in folders:
                raise ChainError("the summary records no build %s" % name)
            argv.append("%s=%s" % (name, folders[name]))
    return argv


def again(args):
    for path in args.summaries:
        path = os.path.abspath(path)
        with open(path, encoding="utf8") as f:
            old = json.load(f)
        if old.get("schema") != SCHEMA or "takes" not in old:
            raise ChainError("%s: not a summary of chain.py" % path)
        folders = {name: build_of(side) for name, side in old["sides"].items()}
        stem = os.path.splitext(os.path.basename(path))[0]
        n = 1
        while os.path.exists(os.path.join(args.runs, "%s-%d" % (stem, n))):
            n += 1
        out = os.path.abspath(os.path.join(args.runs, "%s-%d" % (stem, n)))
        for t in old["takes"]:
            command = take_command(t["command"], out, folders, args.rounds)
            # a process of its own: the record of the take is the command it was given
            code = subprocess.run([sys.executable, os.path.abspath(__file__)] + command).returncode
            if code:
                raise ChainError("the take of %s stopped (status %d); go on with: chain.py %s" % (stem, code, " ".join(command)))
        with open(path, "w", encoding="utf8") as f:
            f.write(json.dumps(summary_of(out), indent=1) + "\n")
        print("chain: %s written from %s" % (path, out), file=sys.stderr)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("builds", nargs="+", metavar="NAME=BUILD")
    t.add_argument("--out", required=True)
    t.add_argument("--rounds", type=int, default=3)
    t.add_argument("--set", action="append", required=True, metavar="FILE[:IDS]")
    t.add_argument("--skip", action="append", default=[], metavar="NAME:IDS")
    t.add_argument("--rest", type=float, default=1.0, help="seconds before each run")
    s = sub.add_parser("summary")
    s.add_argument("directory")
    s.add_argument("--out")
    a = sub.add_parser("again")
    a.add_argument("summaries", nargs="+", metavar="SUMMARY")
    a.add_argument("--rounds", type=int, help="in place of the recorded number")
    a.add_argument("--runs", default=os.path.join(ROOT, "runs", "again"))
    args = ap.parse_args(argv)
    try:
        return {"take": take, "summary": summary, "again": again}[args.cmd](args)
    except (ChainError, quickset.QuickError, sides.SideError, builds.BuildError) as e:
        print("chain: %s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
