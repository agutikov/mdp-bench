#!/usr/bin/env python3
"""Several independent pairs of peers at the same time, each pair on CPUs of its own: what more instances of the library buy.

One pair is the quick set's point (4 KiB messages, 1024 open, four CPUs). Two pairs are two contexts in two processes that share
nothing but the host: the same as two contexts in one process, which the library allows (each has its port, its two threads and its
state). The rate of N pairs is read against N times the rate of one pair, so that the answer to "do more instances scale" is a
ratio. The CPU sets of the pairs are physical cores of the performance kind, none shared.

  tools/bench/instances.py BUILD [--pattern uni|reqresp] [--pairs 1,2] [--rounds 3] [--seconds 7] [--cpus 2,4,6,8:0,10,12,14]

A build is a folder made by tools/builds.py (or any folder holding build/bench-release/src/peer/mdp_peer, or the path of an
mdp_peer). Orientation only: one repeat per round, the host state (mains power, governor) is recorded and the take stops when mains
power is off. Nothing is changed on the host.
"""

import argparse
import json
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mixed_sizes import BLOCK, CONFIG, free_port, host_state, peer_of  # noqa: E402


def pair_commands(peer, pattern, cpus, seconds, seed, workdir, tag):
    port = free_port()
    base = ["setpriv", "--pdeathsig", "KILL", "taskset", "-c", cpus, peer, "--log-level", "warn", "--quiet", "--block-size", BLOCK,
            "--config", CONFIG, "--pattern", pattern]
    resp = base + ["--listen", "127.0.0.1:%d" % port, "--json", os.path.join(workdir, "%s.resp.json" % tag), "--expect-sources", "1",
                   "--verdicts", os.path.join(workdir, "%s.resp.verdicts.json" % tag)]
    req = base + ["--listen", "127.0.0.1:0", "--json", os.path.join(workdir, "%s.req.json" % tag), "--dest", "127.0.0.1:%d" % port,
                  "--verdicts", os.path.join(workdir, "%s.req.verdicts.json" % tag), "--size", "4096", "--duration", "%ds" % seconds,
                  "--warmup", "1s", "--seed", str(seed), "--outstanding", "1024"]
    return resp, req


def one_take(peer, pattern, cpu_sets, seconds, seed, workdir):
    resps, reqs = [], []
    for i, cpus in enumerate(cpu_sets):
        resp, req = pair_commands(peer, pattern, cpus, seconds, seed, workdir, "p%d" % i)
        resps.append(subprocess.Popen(resp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        reqs.append(req)
    time.sleep(0.5)
    senders = [subprocess.Popen(r, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) for r in reqs]
    try:
        for p in senders:
            p.wait(timeout=seconds + 120)
        for p in resps:
            p.wait(timeout=60)
    finally:
        for p in senders + resps:
            if p.poll() is None:
                p.kill()
    rates, cpu = [], []
    for i in range(len(cpu_sets)):
        with open(os.path.join(workdir, "p%d.req.json" % i)) as f:
            req = json.load(f)
        with open(os.path.join(workdir, "p%d.resp.json" % i)) as f:
            resp = json.load(f)
        rates.append(resp["msgs_per_s"] if pattern == "uni" else req["msgs_per_s"])
        cpu.append(req["cpu_ns_per_msg"])
    return {"rate_per_pair": rates, "rate_total": sum(rates), "cpu_ns_per_message": statistics.mean(cpu)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build")
    ap.add_argument("--pattern", default="uni", choices=["uni", "reqresp"])
    ap.add_argument("--pairs", default="1,2", help="the numbers of pairs to take, e.g. 1,2")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--seconds", type=int, default=7)
    ap.add_argument("--cpus", default="2,4,6,8:0,10,12,14", help="the CPU set of each pair, separated by colons")
    a = ap.parse_args()
    peer = peer_of(a.build)
    sets = a.cpus.split(":")
    counts = [int(n) for n in a.pairs.split(",")]
    if max(counts) > len(sets):
        ap.error("%d pairs need %d CPU sets, --cpus has %d" % (max(counts), max(counts), len(sets)))
    state = host_state()
    if "1" not in state["ac_online"]:
        sys.exit("mains power is off: not taking anything (%s)" % state)
    print("host before: %s" % json.dumps(state))
    rows = {n: [] for n in counts}
    scratch = tempfile.mkdtemp(prefix="instances_")
    try:
        for rnd in range(a.rounds):
            for n in counts:
                wd = os.path.join(scratch, "r%d_%d" % (rnd, n))
                os.makedirs(wd)
                row = one_take(peer, a.pattern, sets[:n], a.seconds, rnd + 1, wd)
                rows[n].append(row)
                print("round %d, %d pair(s): %s" % (rnd + 1, n, json.dumps(row)), flush=True)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    print("host after: %s" % json.dumps(host_state()))
    base = statistics.median(r["rate_total"] for r in rows[counts[0]])
    print("\n| pairs | CPUs | messages/s, total (median, min .. max) | per pair | against %d pair(s) x N | CPU ns per message |" % counts[0])
    print("| --- | --- | --- | --- | --- | --- |")
    for n in counts:
        totals = [r["rate_total"] for r in rows[n]]
        med = statistics.median(totals)
        print("| %d | %d | %.0f (%.0f .. %.0f) | %.0f | %.2f | %.0f |" % (n, 4 * n, med, min(totals), max(totals), med / n,
              med / (base * n / counts[0]), statistics.median(r["cpu_ns_per_message"] for r in rows[n])))


if __name__ == "__main__":
    main()
