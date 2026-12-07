#!/usr/bin/env python3
"""raw_reference.py: what one sender thread and what N sender threads of the kernel's datagram path give on this host, for datagrams the size of
MDP's (a 20-byte header and 4096 bytes of payload, one to three `iovec`s), against which the one-way points are read.

  tools/profile/raw_reference.py BUILD OUT.json [--seconds S] [--repeats N] [--cells NAME,NAME...]

BUILD is a build folder of this repository (`tools/builds.py`, `bench_build.sh`); the program is `raw_mmsg` of `tools/bench/` (docs/raw-programs.md):
a busy loop over a pool, counters only. Every cell is taken `--repeats` times (3) and the median of the received rates is kept, every run is listed.
The pins are those of the ladder (`tools/bench/ladder.py`): senders on CPUs 2, 4, 6, 8, receivers on 10, 12, 14. Orientation only: the host state
before and after each run is in the document.

Cells: `iov-*` (one sender, one receiver, the datagram as 1, 2 or 3 `iovec`s), `bufs-*` (the same with the 4 MiB buffers MDP's socket gets),
`senders-N` (N sender threads, N receivers, 4 MiB buffers), `gso-*` and `gro-*` (UDP_SEGMENT, with UDP_GRO: a message of 8 or 15 datagrams cut by the
kernel), at 4116 bytes a datagram and, for the numbers of the ladder, 1024.
"""
import argparse
import json
import os
import statistics
import subprocess
import sys

SEND_CPUS = [2, 4, 6, 8]
RECV_CPUS = [10, 12, 14]
BUF = "4MiB"


def cells():
    """name -> (raw_mmsg options). The datagram is `--iov`; --gso asks the kernel to cut a message of --iov bytes into datagrams of that size."""
    c = {}
    for name, iov in (("1iov", "4116"), ("2iov", "20,4096"), ("3iov", "20,2048,2048")):
        c["iov-" + name] = ["--iov", iov]
        c["bufs-" + name] = ["--iov", iov, "--sndbuf", BUF, "--rcvbuf", BUF]
    for n in (1, 2, 3, 4):
        c["senders-%d" % n] = ["--iov", "20,4096", "--send-threads", str(n), "--recv-threads", str(n), "--sndbuf", BUF, "--rcvbuf", BUF]
    for per in (8, 15):
        c["gso-%d" % per] = ["--iov", str(4116 * per), "--gso", "4116", "--batch", str(max(1, 32 // per)), "--sndbuf", BUF, "--rcvbuf", BUF]
        c["gro-%d" % per] = c["gso-%d" % per] + ["--gro"]
    c["1k-plain"] = ["--iov", "1024"]
    c["1k-gso-8"] = ["--iov", str(1024 * 8), "--gso", "1024", "--batch", "4"]
    c["1k-gro-8"] = c["1k-gso-8"] + ["--gro"]
    return c


def run(build, options, seconds):
    n_send = int(options[options.index("--send-threads") + 1]) if "--send-threads" in options else 1
    n_recv = int(options[options.index("--recv-threads") + 1]) if "--recv-threads" in options else 1
    args = [
        os.path.join(build, "tools", "bench", "raw_mmsg"),
        "--send-cpus", ",".join(str(x) for x in SEND_CPUS[:n_send]),
        "--recv-cpus", ",".join(str(x) for x in RECV_CPUS[:n_recv]),
        "--duration", "%gs" % seconds, "--warmup", "500ms", "--linger", "100ms",
    ] + options
    r = subprocess.run(args, capture_output=True, text=True, check=True)
    d = json.loads(r.stdout)
    tree = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    args[0] = os.path.relpath(args[0], tree)       # the document names no path of the host
    return {"command": args, "rate": d["rates"]["recv_datagrams_per_s"], "send_rate": d["rates"]["send_datagrams_per_s"],
            "recv_per_call": d["rates"]["recv_datagrams_per_call"], "send_per_call": d["rates"]["send_datagrams_per_call"],
            "cpu": d["cpu"], "cpu_busy": d.get("cpu_busy"), "lost_in_window": d["lost_in_window"], "window_s": d["window_s"]}


def host():
    def read(p):
        try:
            with open(p, encoding="utf8") as f:
                return f.read().strip()
        except OSError:
            return "?"
    return {"ac_online": read("/sys/class/power_supply/ACAD/online"), "profile": read("/sys/firmware/acpi/platform_profile"),
            "governor": read("/sys/devices/system/cpu/cpu2/cpufreq/scaling_governor"), "load": read("/proc/loadavg").split()[:3]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("build")
    ap.add_argument("out")
    ap.add_argument("--seconds", type=float, default=3.0)
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--cells", default="")
    args = ap.parse_args()
    table = cells()
    names = args.cells.split(",") if args.cells else list(table)
    doc = {"cells": {}}
    for name in names:
        runs = []
        for _ in range(args.repeats):
            before = host()
            r = run(os.path.abspath(args.build), table[name], args.seconds)
            r["host_before"], r["host_after"] = before, host()
            runs.append(r)
        med = statistics.median(r["rate"] for r in runs)
        doc["cells"][name] = {"median_rate": med, "runs": runs}
        print("%-12s %12.0f /s  (%s)" % (name, med, " ".join("%.0f" % r["rate"] for r in runs)), file=sys.stderr)
    with open(args.out, "w", encoding="utf8") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
