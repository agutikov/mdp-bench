#!/usr/bin/env python3
"""ladder_cumulative.py: the one-way 1 KiB rate through four pairs of calls of the library at several revisions, taken alternately.

  ladder_cumulative.py take [--rounds N] [--out FILE] NAME=REV ...

Each side is the library and this repository at REV (a tag, as `tools/builds.py make` builds it, in `build/sides/ab-NAME`), and its
`mdp_calls`. A round takes every API once on every side, side after side, the first side of the order moving one place each round,
so that a drift of the host falls on every side alike; each run is `mdp_calls` pinned to the CPUs of the ladder's levels, with the host
state read before and after and thrown away when mains power was offline. The runs, with their commands, are written to
results/ladder/cumulative.json, which `tools/ladder.py` of the process repository turns into the table of the ladder page.

The four pairs of calls are the ones the stages changed: send() and receive(); send() and take(); claim() and commit() with receive();
claim(), commit() with take() and release(). Orientation only: three seconds a run.
"""
import argparse
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import builds  # noqa: E402
import ladder  # noqa: E402
import ladder_levels  # noqa: E402

APIS = (("send/receive", []), ("send/take", ["--recv", "take"]), ("claim/receive", ["--send", "claim"]), ("claim/take", ["--send", "claim", "--recv", "take"]))
SECONDS, WARMUP = 3, 1
REST = 3  # seconds between two runs


def side_folder(name, rev):
    """The build folder of `name` at `rev` with the program mdp_calls built."""
    folder = builds.make("ab-" + name, rev, bench_rev=rev)
    builds.run(["ninja", "-C", folder, "tools/mdp_calls/mdp_calls"])
    return folder


def take(args):
    sides = [s.partition("=")[::2] for s in args.sides]
    folders, commits = {}, {}
    for name, rev in sides:
        folders[name] = side_folder(name, rev)
        commits[name] = {"mdp": builds.git(ladder.mdp_source(), "rev-parse", rev + "^{commit}"), "bench": builds.git(ROOT, "rev-parse", rev + "^{commit}")}
    runs = []
    for n in range(args.rounds):
        order = sides[n % len(sides):] + sides[:n % len(sides)]
        for api, extra in APIS:
            for name, _ in order:
                time.sleep(REST)
                quiet = ladder.wait_for_quiet()
                argv = ["taskset", "-c", ladder_levels.LIBRARY_CPUS, os.path.join(folders[name], "tools", "mdp_calls", "mdp_calls")] + extra + \
                       ["--duration", "%ds" % SECONDS, "--warmup", "%ds" % WARMUP]

                def run(argv=argv):
                    p = subprocess.run(argv, capture_output=True, text=True, timeout=120)
                    return json.loads(p.stdout), p.returncode

                got = ladder.measured("%s %s round %d" % (name, api, n + 1), lambda: run())
                doc, status = got["result"]
                cpu = sum(sum(doc[side]["cpu_ns_per_message"].values()) for side in ("sender", "receiver"))
                row = {"side": name, "api": api, "round": n + 1, "rate": doc["rates"]["messages_per_s"], "cpu_ns": cpu, "exit": status,
                       "all_once": doc["accounting"]["all_once"], "busy_before": quiet, "load": got["before"].get("load"), "reasons": got["reasons"],
                       "command": ["mdp_calls"] + argv[4:]}
                runs.append(row)
                print("ladder: %s %s round %d: %.3f M" % (name, api, n + 1, row["rate"] / 1e6), file=sys.stderr, flush=True)
    doc = {"schema": 1, "fingerprint": ladder.fingerprint(), "rounds": args.rounds, "sides": commits, "order": [n for n, _ in sides],
           "apis": [a for a, _ in APIS], "seconds": SECONDS, "cpus": ladder_levels.LIBRARY_CPUS, "runs": runs}
    with open(args.out, "w") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    print(args.out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("--rounds", type=int, default=6)
    t.add_argument("--out", default=os.path.join(ROOT, "results", "ladder", "cumulative.json"))
    t.add_argument("sides", nargs="+", metavar="NAME=REV")
    args = p.parse_args()
    return {"take": take}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
