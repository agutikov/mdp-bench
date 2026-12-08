#!/usr/bin/env python3
"""operating_point.py: where a point of the quick set sits, side by side for the two builds of a take.

  tools/bench/operating_point.py TAKE_DIR [--points ID,ID...]

TAKE_DIR is the directory of `run_benchmarks.sh quick A B --out TAKE_DIR` (it holds `a/` and `b/` with the run folders). For every
point it prints a table of the medians over the rounds, one column per build, read from the run records and the time series of the runs:

  rate                     the rate the point is judged by, messages (or requests) a second at the receiving (or requesting) peer
  datagrams per recvmmsg   datagrams the receive thread took per call that returned datagrams, per role (whole run)
  datagrams per sendmmsg   the same for the send thread
  recvmmsg calls a second  how often the receive thread went to the socket
  busy share               CPU seconds of a library thread over the seconds the process was observed (1.0: one CPU), user and system;
                           the application's own threads (the peer's generator and checker) apart
  depths                   the gauges of the time series after the first 2.5 s: the sender's pending transmissions, the receiver's
                           pending confirmations (ids confirmed and not yet passed by the sender's watermark) and the delivery queue,
                           mean and largest
  kernel drops, retransmissions   datagrams the receiving socket dropped (its buffer was full) and data datagrams sent again

The roles are `req` (the sending, requesting peer) and `resp` (the receiving, responding peer). Orientation only, like every number of
the quick set.
"""
import argparse
import csv
import glob
import json
import os
import statistics
import sys

POINTS = {
    ("msgsize_iops", True): "oneway-4k-consume",
    ("msgsize_iops", False): "oneway-4k",
    ("reqresp_outstanding_mtu9000", True): "rr-1024-consume",
    ("reqresp_outstanding_mtu9000", False): "rr-1024",
}
GAUGES = ("pending_transmissions", "pending_confirmations", "delivery_queue_length")
SKIP_MS = 2500.0


def read_run(folder):
    """{(role, name): value} of one run folder, or None for a sweep that is not one of the four points."""
    with open(os.path.join(folder, "run.json"), encoding="utf8") as f:
        record = json.load(f)
    with open(os.path.join(folder, "commands.txt"), encoding="utf8") as f:
        consume = "--consume-only" in f.read()
    point = POINTS.get((record["bench"]["sweep"], consume))
    if point is None:
        return None, None
    out = {}
    series = {}
    with open(os.path.join(folder, "series.csv"), encoding="utf8") as f:
        for row in csv.DictReader(f):
            if row["scope"] != "instance" or float(row["t_ms"]) < SKIP_MS:
                continue
            for g in GAUGES:
                series.setdefault((row["run_peer"], g), []).append(float(row[g]))
    for p in record["peers"]:
        role, summary, coll = p["name"], p["summary"], p["collectors"]
        observed = coll["process"]["observed_s"]
        threads = {t["name"]: t for t in coll["process"]["threads"]}
        out[(role, "rate")] = summary["primary_value"]
        for thread in ("mdp-engine", "mdp-recv", "mdp-send"):  # a build has the engine, or the other two
            if thread in threads:
                out[(role, thread + " busy")] = threads[thread]["cpu_s"] / observed
        out[(role, "application busy")] = sum(t["cpu_s"] for n, t in threads.items() if n.startswith("peer-") or n == "mdp_peer") / observed
        io = summary["stats"]["io"]
        out[(role, "datagrams per recvmmsg")] = io["recvmmsg_datagrams"] / max(io["recvmmsg_calls"], 1)
        out[(role, "datagrams per sendmmsg")] = io["sendmmsg_datagrams"] / max(io["sendmmsg_calls"], 1)
        out[(role, "recvmmsg calls a second")] = io["recvmmsg_calls"] / observed
        sockets = coll["sockets"]
        out[(role, "kernel drops")] = sockets.get("drops", 0) if sockets.get("available") else float("nan")
        out[(role, "data retransmissions")] = summary["stats"]["counters"]["retransmissions_data"]
        for g in GAUGES:
            values = series.get((role, g)) or [0.0]
            out[(role, g + " mean")] = statistics.mean(values)
            out[(role, g + " max")] = max(values)
    return point, out


def collect(take):
    sides = {}
    for side in ("a", "b"):
        for run in sorted(glob.glob(os.path.join(take, side, "*", "*", "run.json"))):
            point, values = read_run(os.path.dirname(run))
            if point is not None:
                sides.setdefault((point, side), []).append(values)
    return sides


def median(runs, key):
    values = [r[key] for r in runs if key in r]
    return statistics.median(values) if values else float("nan")


def fmt(v):
    if v != v:
        return "-"
    return "%.3g" % v if abs(v) < 10 else "%d" % round(v)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("take")
    ap.add_argument("--points", default="")
    a = ap.parse_args(argv)
    sides = collect(a.take)
    wanted = [p for p in a.points.split(",") if p] or list(dict.fromkeys(POINTS.values()))
    rows = [("rate", "rate"), ("datagrams per recvmmsg", "datagrams per recvmmsg"), ("recvmmsg calls a second", "recvmmsg calls a second"),
            ("datagrams per sendmmsg", "datagrams per sendmmsg"), ("mdp-engine busy", "mdp-engine busy"),
            ("mdp-recv busy", "mdp-recv busy"), ("mdp-send busy", "mdp-send busy"),
            ("application busy", "application busy"), ("pending_transmissions mean", "pending transmissions, mean"),
            ("pending_transmissions max", "pending transmissions, largest"), ("pending_confirmations mean", "pending confirmations, mean"),
            ("pending_confirmations max", "pending confirmations, largest"), ("delivery_queue_length mean", "delivery queue, mean"),
            ("delivery_queue_length max", "delivery queue, largest"), ("kernel drops", "kernel drops"), ("data retransmissions", "data retransmissions")]
    for point in wanted:
        ra, rb = sides.get((point, "a")), sides.get((point, "b"))
        if not ra or not rb:
            continue
        print("### %s (%d and %d runs)\n" % (point, len(ra), len(rb)))
        print("| | role | A | B |\n| --- | --- | --- | --- |")
        for key, label in rows:
            for role in ("req", "resp"):
                print("| %s | %s | %s | %s |" % (label, role, fmt(median(ra, (role, key))), fmt(median(rb, (role, key)))))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
