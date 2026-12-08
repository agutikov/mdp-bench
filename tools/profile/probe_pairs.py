#!/usr/bin/env python3
"""probe_pairs.py PEER [--pairs N,N] [--fanin N,N] [--rounds N] [--config KEYS] [--json FILE]: one-way 1 KiB, consumed, with many connections at once.

Two shapes, both over loopback, unpinned (the scheduler places the threads on all CPUs of the host), checksum off:

  pairs   N independent pairs of processes, each one sender and one receiver, 4096 messages open each; the total is the sum
  fanin   N senders into one receiving process, 1024 messages open each; the total is what the one receiver counted

Every run is 1 s of warm-up and 5 s of window, the library with --config (default: both histograms on, as the quick set runs). A take for orientation: nothing is pinned, no run record is written, no verdict is
read beyond the exit status; the least, median and largest total of the rounds are printed with the share of bytes sent again.
"""
import argparse
import json
import os
import socket
import statistics
import subprocess
import sys
import tempfile

CONFIG = "checksum=off;latency_histograms=true;recovery_histograms=true"


def ports(n):
    socks = [socket.socket(socket.AF_INET, socket.SOCK_DGRAM) for _ in range(n)]
    for s in socks:
        s.bind(("127.0.0.1", 0))
    out = [s.getsockname()[1] for s in socks]
    for s in socks:
        s.close()
    return out


def one(peer, shape, n, folder, config=CONFIG):
    """(messages a second, largest share of bytes sent again) of one run, or an exception that names the peer that failed."""
    common = [peer, "--log-level", "warn", "--quiet", "--block-size", "1KiB", "--config", config, "--consume-only", "--pattern", "uni"]
    receivers = n if shape == "pairs" else 1
    free = ports(receivers + n)
    procs, reports = [], []

    def start(name, extra):
        path = os.path.join(folder, name + ".json")
        procs.append((name, subprocess.Popen(common + ["--json", path] + extra, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)))
        reports.append((name, path))

    for i in range(receivers):
        start("rx%d" % i, ["--listen", "127.0.0.1:%d" % free[i], "--expect-sources", "1" if shape == "pairs" else str(n)])
    for i in range(n):
        start("tx%d" % i, ["--listen", "127.0.0.1:%d" % free[receivers + i], "--dest", "127.0.0.1:%d" % free[i % receivers],
                           "--size", "1024", "--warmup", "1s", "--duration", "5s", "--seed", str(i + 1),
                           "--outstanding", "4096" if shape == "pairs" else "1024"])
    try:
        for name, p in procs:
            if p.wait(timeout=120) != 0:
                raise RuntimeError("%s of %s %d: exit status %d" % (name, shape, n, p.returncode))
    finally:
        for _, p in procs:
            if p.poll() is None:
                p.kill()
    total, again = 0.0, 0.0
    for name, path in reports:
        with open(path, encoding="utf8") as f:
            report = json.load(f)
        if name.startswith("rx"):
            total += report["msgs_per_s"]
        else:
            again = max(again, report.get("retransmitted_bytes_share", 0.0))
    return total, again


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("peer", help="the mdp_peer binary of a release build")
    ap.add_argument("--pairs", default="1,2,4,8")
    ap.add_argument("--fanin", default="1,2,4,8")
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--config", default=CONFIG, help="the keys of the library of every process")
    ap.add_argument("--json", help="write the readings here too")
    a = ap.parse_args()
    shapes = [(s, int(n)) for s, arg in (("pairs", a.pairs), ("fanin", a.fanin)) for n in arg.split(",") if n]
    runs = {s: [] for s in shapes}
    failed = 0
    with tempfile.TemporaryDirectory() as folder:
        for r in range(a.rounds):
            print("round %d" % (r + 1), file=sys.stderr, flush=True)
            for shape, n in shapes:
                try:
                    runs[(shape, n)].append(one(a.peer, shape, n, folder, a.config))
                except (RuntimeError, subprocess.TimeoutExpired, OSError, ValueError) as e:
                    failed += 1
                    print("left out: %s" % e, file=sys.stderr, flush=True)
    rows = []
    print("| shape | N | thousands of messages a second, in all: median (least..largest, runs) | bytes sent again, largest share |")
    print("| --- | --- | --- | --- |")
    for shape, n in shapes:
        got = runs[(shape, n)]
        if not got:
            print("| %s | %d | no run | |" % (shape, n))
            continue
        totals = [t for t, _ in got]
        row = {"shape": shape, "n": n, "msgs_per_s": totals, "retransmitted_bytes_share": [g for _, g in got]}
        rows.append(row)
        print("| %s | %d | %.0f (%.0f..%.0f, n=%d) | %.4f |" % (shape, n, statistics.median(totals) / 1e3, min(totals) / 1e3,
                                                                max(totals) / 1e3, len(totals), max(g for _, g in got)))
    if a.json:
        with open(a.json, "w", encoding="utf8") as f:
            json.dump({"cpus": os.cpu_count(), "config": a.config, "runs": rows}, f, indent=1)
            f.write("\n")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
