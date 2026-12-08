#!/usr/bin/env python3
"""probe_rates.py: the rates of the probe points of probe_1k.toml, one build under one or several settings of MDP_PROBE.

  tools/profile/probe_rates.py take BUILD OUT [--points ID,ID...] [--settings S,S...] [--rounds N] [--cpus LIST]
  tools/profile/probe_rates.py report OUT [--json FILE]

A setting is the value of the environment variable MDP_PROBE for both processes, its own commas written `+` (`none` for a build that
reads no such variable, or for the probe build as it is). The variable is read only by a library built from the branch experiment/profile-probes of mdp
(`tools/builds.py make NAME --mdp experiment/profile-probes --bench REV`), which can slow one place of the data path by a given time
(delay_send, delay_tx, delay_rx, delay_take, delay_event, in nanoseconds a message), signal its queues once a receive batch
(notify_batch=1) or drop the per-datagram counters (no_counters=1): src/mdp/probe.h there. Rounds are interleaved over the settings;
each is a take of the quick runner in OUT/SETTING.rN. `report` prints the median rate per point and setting, with the least and the
largest, and the change against `none`. Orientation only, as everything the quick runner takes.
"""
import argparse
import glob
import json
import os
import statistics
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SET = os.path.join(ROOT, "tools", "profile", "probe_1k.toml")


def name_of(setting):
    return "+".join(x[:-2] if x.endswith("=1") else x for x in setting.split("+"))


def take(a):
    settings = a.settings.split(",")
    for n in range(1, a.rounds + 1):
        for setting in settings:
            env = dict(os.environ)
            env.pop("MDP_PROBE", None)
            if setting != "none":
                env["MDP_PROBE"] = setting.replace("+", ",")
            argv = [os.path.join(ROOT, "run_benchmarks.sh"), "quick", os.path.abspath(a.build), "--no-build", "--set", SET, "--only", a.points,
                    "--out", os.path.join(os.path.abspath(a.out), "%s.r%d" % (name_of(setting), n))]
            if a.cpus:
                argv += ["--cpus", a.cpus]
            r = subprocess.run(argv, env=env, capture_output=True, text=True)
            if r.returncode not in (0, 2):  # 2: no counted run; the report says which
                raise SystemExit("%s: %s" % (setting, r.stderr[-600:]))
        print("round %d" % n, flush=True)


def readings(out):
    """{(point, setting): [rates]} of every take under `out`."""
    rates = {}
    for path in sorted(glob.glob(os.path.join(out, "**", "quick.json"), recursive=True)):
        folder = os.path.dirname(path)
        setting = os.path.basename(folder).rsplit(".r", 1)[0]
        with open(path, encoding="utf8") as f:
            doc = json.load(f)
        for t in doc["takes"]:
            for pair in t["pairs"]:
                for run in glob.glob(os.path.join(folder, "a", "*", pair["a"], "run.json")):
                    with open(run, encoding="utf8") as f:
                        peers = {p["name"]: p for p in json.load(f)["peers"]}
                    summary = peers["resp"].get("summary") or {}
                    if summary.get("msgs_per_s"):
                        rates.setdefault((pair["point"], setting), []).append(summary["msgs_per_s"])
    return rates


def report(a):
    rates = readings(a.out)
    points = sorted({p for p, _ in rates})
    settings = sorted({s for _, s in rates}, key=lambda s: (s != "none", s))
    print("| setting | " + " | ".join(points) + " |")
    print("| --- |" + " --- |" * len(points))
    for s in settings:
        cells = []
        for p in points:
            v = rates.get((p, s))
            if not v:
                cells.append("")
                continue
            cell = "%.0f (%.0f..%.0f, n=%d)" % (statistics.median(v) / 1000, min(v) / 1000, max(v) / 1000, len(v))
            base = rates.get((p, "none"))
            if base and s != "none":
                cell += " %+.1f %%" % (100 * (statistics.median(v) / statistics.median(base) - 1))
            cells.append(cell)
        print("| %s | " % s + " | ".join(cells) + " |")
    print("\nthousands of messages a second the receiver counted: median (least..largest, runs)")
    if a.json:
        with open(a.json, "w", encoding="utf8") as f:
            json.dump({"%s %s" % k: v for k, v in sorted(rates.items())}, f, indent=1, sort_keys=True)
            f.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("build")
    t.add_argument("out")
    t.add_argument("--points", default="consume-1024,consume-4096,writing-1024")
    t.add_argument("--settings", default="none")
    t.add_argument("--rounds", type=int, default=3)
    t.add_argument("--cpus")
    r = sub.add_parser("report")
    r.add_argument("out")
    r.add_argument("--json")
    a = ap.parse_args()
    take(a) if a.cmd == "take" else report(a)


if __name__ == "__main__":
    main()
