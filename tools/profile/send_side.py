#!/usr/bin/env python3
"""send_side.py: what bounds a one-way point when no thread of the library is saturated, read from a take.

  tools/profile/send_side.py take BUILD OUT [--points ID,ID...] [--rounds N] [--set FILE]
  tools/profile/send_side.py report OUT [--points ID,ID...] [--json FILE]

`take` runs the quick-set points (default `oneway-4k`, `oneway-4k-consume`, `rr-1024-consume`) of BUILD, a build of
`tools/builds.py`, N rounds each (3), with the socket tap (`syscall_tap.c`, preloaded by a copy of the build) and a sampler of the
receiver's socket queue and drops (`/proc/net/udp`, every 20 ms); `--set` names another file of points (`tools/bench/quick_datagram_sizes.toml`: the
1 KiB points); BUILD may be a counting build of the library (`MDP_COUNT_DIR`,
written by the threads when they end), then the report also has the rounds, phases, waits and queue depths of the send thread.
`report` reads what `take` wrote and prints one table per point: the medians over the rounds, one row per measurement of the
diagnosis table .

Orientation only, like every number of the quick set: the host state is in the take's `quick.json`.
"""
import argparse
import csv
import glob
import json
import os
import re
import statistics
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
POINTS = ("oneway-4k", "oneway-4k-consume", "rr-1024-consume")
SKIP_S = 1.0  # the warm-up of the points


# ---- the take ------------------------------------------------------------------------------------------------------------


def sample_udp(stop, path, interval=0.02):
    """Appends one line per UDP socket per sample: time, local port, receive queue bytes, drops."""
    with open(path, "w", encoding="utf8") as out:
        while not stop.is_set():
            t = time.monotonic()
            with open("/proc/net/udp", encoding="utf8") as f:
                rows = f.read().splitlines()[1:]
            for row in rows:
                c = row.split()
                port = int(c[1].split(":")[1], 16)
                rxq = int(c[4].split(":")[1], 16)
                out.write("%.4f %d %d %s\n" % (t, port, rxq, c[-1]))
            stop.wait(interval)


def take(args):
    out = os.path.abspath(args.out)
    os.makedirs(out, exist_ok=True)
    tap_so = os.path.join(out, "syscall_tap.so")
    subprocess.run(
        ["gcc", "-O2", "-fPIC", "-shared", "-Wall", "-o", tap_so, os.path.join(HERE, "syscall_tap.c"), "-ldl", "-lpthread"], check=True
    )
    tapped = os.path.join(ROOT, "build", "sides", "tap-" + os.path.basename(out))
    if os.path.isdir(tapped):
        subprocess.run(["rm", "-rf", "--", tapped], check=True)
    subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "builds.py"), "preload", "tap-" + os.path.basename(out), "--from", args.build, "--lib", tap_so],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    tapped_build = os.path.join(tapped, "bench-release")
    for point in args.points.split(","):
        pdir = os.path.join(out, point)
        os.makedirs(os.path.join(pdir, "tap"), exist_ok=True)
        env = dict(os.environ, MDP_TAP_DIR=os.path.join(pdir, "tap"), MDP_COUNT_DIR=os.path.join(pdir, "tap"))
        stop = threading.Event()
        sampler = threading.Thread(target=sample_udp, args=(stop, os.path.join(pdir, "udp.txt")))
        sampler.start()
        try:
            subprocess.run(
                [os.path.join(ROOT, "run_benchmarks.sh"), "quick", tapped_build, "--no-build", "--only", point, "--rounds", str(args.rounds), "--out", os.path.join(pdir, "quick")]
                + (["--set", os.path.abspath(args.set)] if args.set else []),
                check=True,
                env=env,
            )
        finally:
            stop.set()
            sampler.join()


# ---- the readings ---------------------------------------------------------------------------------------------------------


def hist_mean(h):
    return h["sum"] / h["n"] if h["n"] else 0.0


def lin_share_at_least(h, k):
    return sum(h["bins"][k:]) / h["n"] if h["n"] else 0.0


def lin_pct(h, p):
    if not h["n"]:
        return 0
    need, seen = p * h["n"], 0
    for v, c in enumerate(h["bins"]):
        seen += c
        if seen >= need:
            return v
    return len(h["bins"]) - 1


def lg_pct(h, p):
    """Upper bound of the power-of-two bucket that holds the p-quantile."""
    if not h["n"]:
        return 0
    need, seen = p * h["n"], 0
    for k, c in enumerate(h["bins"]):
        seen += c
        if seen >= need:
            return (1 << k) - 1 if k else 0
    return h["max"]


def load(path):
    with open(path, encoding="utf8") as f:
        return json.load(f)


def thread_of(tap, name):
    for t in tap["threads"]:
        if t["name"] == name:
            return t
    return None


def series_rows(folder, who):
    with open(os.path.join(folder, "series.csv"), encoding="utf8") as f:
        return [r for r in csv.DictReader(f) if r["run_peer"] == who and r["scope"] == "instance"]


def socket_series(udp_path, port):
    """[(seconds since the first sample with a queue, receive queue bytes, drops)] of the socket on `port`."""
    rows = []
    with open(udp_path, encoding="utf8") as f:
        for line in f:
            t, p, q, d = line.split()
            if int(p) == port:
                rows.append((float(t), int(q), int(d)))
    start = next((t for t, q, _ in rows if q > 0), rows[0][0] if rows else 0.0)
    return [(t - start, q, d) for t, q, d in rows]


def run_metrics(folder, pdir):
    rj = load(os.path.join(folder, "run.json"))
    peers = {p["name"]: p for p in rj["peers"]}
    req, resp = peers["req"], peers["resp"]
    m = {}
    oneway = req["summary"]["pattern"] == "uni"
    m["rate"] = (resp if oneway else req)["summary"]["msgs_per_s"]
    units = resp["summary"]["rx_messages"] if oneway else req["summary"]["tx_messages"]
    m["cpu_ns_per_unit"] = sum(p["collectors"]["process"]["cpu_s"] for p in (req, resp)) / max(1, units) * 1e9
    # threads: busy share, user and system, switches a second
    for name, p in peers.items():
        c = p["collectors"]["process"]
        for t in c["threads"]:
            if t["name"].startswith("mdp_peer") or t["cpu_s"] < 0.05:
                continue
            key = "%s.%s" % (name, t["name"])
            m[key + ".busy"] = t["cpu_share"]
            m[key + ".user"] = t["user_s"] / c["observed_s"]
            m[key + ".sys"] = t["system_s"] / c["observed_s"]
            m[key + ".vol_s"] = t["voluntary_ctxt_switches"] / c["observed_s"]
            m[key + ".invol_s"] = t["involuntary_ctxt_switches"] / c["observed_s"]
    # the library's own counters
    rs, qs = req["summary"]["stats"], resp["summary"]["stats"]
    rc, qc = rs["counters"], qs["counters"]
    data = rc["tx_data_packets"] or 1
    m["conf_datagrams_per_data"] = qc["tx_confirmation_packets"] / data if oneway else 0
    m["conf_entries_repeated_per_message"] = qc["retransmissions_confirmation"] / max(1, qc["messages_received"])
    m["conf_entries_per_datagram"] = (qc["messages_received"] + qc["retransmissions_confirmation"]) / max(1, qc["tx_confirmation_packets"])
    m["data_retransmitted"] = rc["retransmissions_data"]
    m["sender_ignored_entries_per_message"] = rc["confirmations_ignored"] / max(1, rc["messages_confirmed"])
    m["sendmmsg_per_call.req"] = rs["io"]["sendmmsg_datagrams"] / max(1, rs["io"]["sendmmsg_calls"])
    m["recvmmsg_per_call.resp"] = qs["io"]["recvmmsg_datagrams"] / max(1, qs["io"]["recvmmsg_calls"])
    m["recvmmsg_per_call.req"] = rs["io"]["recvmmsg_datagrams"] / max(1, rs["io"]["recvmmsg_calls"])
    lat = rs["latency"]
    for k in ("queue_wait", "network", "confirm"):
        m["lib_%s_mean_us" % k] = hist_mean({"n": lat[k]["count"], "sum": lat[k]["sum_ns"]}) / 1000
        m["lib_%s_p50_us" % k] = lat[k]["p50_ns"] / 1000
        m["lib_%s_p99_us" % k] = lat[k]["p99_ns"] / 1000
    m["app_confirm_mean_us"] = req["summary"]["confirm_us_mean"]
    open_messages = req["summary"]["outstanding"]
    m["little_residence_us"] = open_messages / m["rate"] * 1e6 if m["rate"] else 0
    # the receiver's socket
    sk = resp["collectors"]["sockets"]
    m["resp.recvq_peak_kb"] = sk["ss"]["recv_q_peak"] / 1024 if sk["ss"].get("available") else 0
    m["resp.drops"] = sk["drops"]
    m["resp.udp_rcvbuf_errors"] = resp["collectors"]["kernel"]["udp"]["rcvbuf_errors"]
    port = int(resp["summary"]["listen"].rsplit(":", 1)[1])
    ss = socket_series(os.path.join(pdir, "udp.txt"), port)
    drops = [(t, d) for t, _, d in ss]
    first = next(((t, d) for t, d in drops if d > 0), None)
    m["drops_first_at_s"] = first[0] if first else 0
    m["drops_in_first_0.5s"] = max((d for t, d in drops if t <= 0.5), default=0)
    m["drops_after_1s"] = (drops[-1][1] - max((d for t, d in drops if t <= 1.0), default=0)) if drops else 0
    # the rate in 100 ms steps (data datagrams the receiver took), after the warm-up
    rows = series_rows(folder, "resp" if oneway else "req")
    key = "rx_data_packets"
    steps = []
    for a, b in zip(rows, rows[1:]):
        dt = (float(b["t_ms"]) - float(a["t_ms"])) / 1000
        if dt > 0:
            steps.append((float(b["t_ms"]) / 1000, (float(b[key]) - float(a[key])) / dt))
    live = [r for t, r in steps if r > 0]
    mid = statistics.median(live) if live else 0
    m["steps_below_half_median"] = sum(1 for _, r in steps if mid and r < mid / 2 and r >= 0) if mid else 0
    m["steps_total"] = len(steps)
    return m, req, resp


def thread_taps(pdir, pid):
    p = os.path.join(pdir, "tap", "%d-tap.json" % pid)
    return load(p) if os.path.exists(p) else None


def count_file(pdir, pid, what):
    p = os.path.join(pdir, "tap", "%d-%s.json" % (pid, what))
    return load(p) if os.path.exists(p) else None


def site_name(obj, offset, cache={}):
    """The function that asked for a lock at `offset` of `obj` (addr2line, the return address less one): the innermost frame of the
    inline chain that is not the standard library's lock."""
    if (obj, offset) not in cache:
        name = "?"
        if os.path.exists(obj) and offset:
            r = subprocess.run(["addr2line", "-e", obj, "-i", "-f", "-C", hex(offset - 1)], capture_output=True, text=True)
            lines = r.stdout.splitlines()
            for function, where in zip(lines[0::2], lines[1::2]):
                if not re.match(r"(std::|__gthread|__gnu_cxx|pthread)", function) and "/include/c++/" not in where:
                    name = re.sub(r"\(.*", "", function.replace("(anonymous namespace)::", ""))
                    break
        cache[(obj, offset)] = name
    return cache[(obj, offset)]


def tap_metrics(pdir, req, resp):
    m = {}
    for role, p in (("req", req), ("resp", resp)):
        pid = p["collectors"]["process"]["pid"]
        tap = thread_taps(pdir, pid)
        observed = p["collectors"]["process"]["observed_s"]
        if tap:
            for t in tap["threads"]:
                n = t["name"]
                if t["sendmmsg"]["got"]["n"]:
                    c = t["sendmmsg"]
                    m["%s.%s.sendmmsg_calls_s" % (role, n)] = c["got"]["n"] / observed
                    m["%s.%s.sendmmsg_dgrams_per_call" % (role, n)] = hist_mean(c["got"])
                    m["%s.%s.sendmmsg_share_full" % (role, n)] = lin_share_at_least(c["got"], 32)
                    m["%s.%s.sendmmsg_p50" % (role, n)] = lin_pct(c["got"], 0.5)
                    m["%s.%s.sendmmsg_wall_us_per_call" % (role, n)] = c["wall"]["sum"] / c["got"]["n"] / 1000
                    m["%s.%s.sendmmsg_cpu_us_per_call" % (role, n)] = c["cpu_sum"] / c["got"]["n"] / 1000
                    m["%s.%s.sendmmsg_wall_ns_per_dgram" % (role, n)] = c["wall"]["sum"] / c["got"]["sum"]
                    m["%s.%s.sendmmsg_cpu_ns_per_dgram" % (role, n)] = c["cpu_sum"] / c["got"]["sum"]
                    m["%s.%s.sendmmsg_wall_share" % (role, n)] = c["wall"]["sum"] / 1e9 / observed
                if t["recvmmsg"]["got"]["n"]:
                    c = t["recvmmsg"]
                    m["%s.%s.recvmmsg_calls_s" % (role, n)] = c["got"]["n"] / observed
                    m["%s.%s.recvmmsg_dgrams_per_call" % (role, n)] = hist_mean(c["got"])
                    m["%s.%s.recvmmsg_p50" % (role, n)] = lin_pct(c["got"], 0.5)
                    m["%s.%s.recvmmsg_share_1" % (role, n)] = c["got"]["bins"][1] / c["got"]["n"] if len(c["got"]["bins"]) > 1 else 0
                    m["%s.%s.recvmmsg_share_ge_32" % (role, n)] = lin_share_at_least(c["got"], 32)
                    m["%s.%s.recvmmsg_blocked_share" % (role, n)] = max(0.0, c["wall"]["sum"] - c["cpu_sum"]) / 1e9 / observed
                    m["%s.%s.recvmmsg_cpu_ns_per_dgram" % (role, n)] = c["cpu_sum"] / c["got"]["sum"]
                if t["cond_calls"]:
                    m["%s.%s.cond_waits_s" % (role, n)] = t["cond_calls"] / observed
                    m["%s.%s.cond_timeout_share" % (role, n)] = t["cond_timeouts"] / t["cond_calls"]
                    m["%s.%s.cond_wait_share" % (role, n)] = (t["cond_woken"]["sum"] + t["cond_timed_out"]["sum"]) / 1e9 / observed
                waits = {}
                for site in t.get("mutex_sites", []):
                    where = site_name(site["object"], site["offset"])
                    waits[where] = waits.get(where, 0.0) + site["ns"] / 1e9 / observed
                for where, share in waits.items():
                    if share >= 0.005:
                        m["%s.%s.mutex_wait_at.%s" % (role, n, where)] = share
                if t["mutex_contended"] and t["mutex_calls"]:
                    m["%s.%s.mutex_contended_share" % (role, n)] = t["mutex_contended"] / t["mutex_calls"]
                    m["%s.%s.mutex_wait_share" % (role, n)] = t["mutex_wait"]["sum"] / 1e9 / observed
        s = count_file(pdir, pid, "send")
        if s:
            wall = s["round_ns"]["sum"] / 1e9
            m["%s.send.rounds_s" % role] = s["rounds"] / wall
            m["%s.send.rounds_sent_share" % role] = s["rounds_sent"] / max(1, s["rounds"])
            for k in ("service", "data", "build", "send", "wait"):
                m["%s.send.phase_%s_share" % (role, k)] = s["ns_" + k] / 1e9 / wall
            m["%s.send.batch_mean" % role] = hist_mean(s["batch"])
            m["%s.send.data_per_round_mean" % role] = hist_mean(s["data_per_round"])
            m["%s.send.conf_per_round_mean" % role] = hist_mean(s["conf_per_round"])
            m["%s.send.round_us_mean" % role] = s["round_ns"]["sum"] / s["round_ns"]["n"] / 1000
            m["%s.send.busy_round_us_mean" % role] = s["busy_round_ns"]["sum"] / max(1, s["busy_round_ns"]["n"]) / 1000
            c = max(1, s["collects"])
            m["%s.send.collect_full_share" % role] = s["reason_full"] / c
            m["%s.send.collect_queue_empty_share" % role] = s["reason_queue_empty"] / c
            m["%s.send.collect_span_share" % role] = s["reason_span"] / c
            m["%s.send.queue_before_mean" % role] = s["queue_before"]["sum"] / max(1, s["queue_before"]["n"])
            m["%s.send.queue_before_max" % role] = s["queue_before"]["max"]
            m["%s.send.span_max" % role] = s["span_max"]
            m["%s.send.span_mean" % role] = s["span_before"]["sum"] / max(1, s["span_before"]["n"])
            w = max(1, s["wait_entered"] + s["wait_skipped"])
            m["%s.send.waits_s" % role] = s["wait_entered"] / wall
            m["%s.send.wait_notified_share" % role] = s["wait_notified"] / w
            m["%s.send.wait_timeout_share" % role] = s["wait_timeout"] / w
            m["%s.send.wait_skipped_share" % role] = s["wait_skipped"] / w
            m["%s.send.pauses_s" % role] = s["pauses"] / wall
            m["%s.send.pause_time_share" % role] = s["pause_ns"] / 1e9 / wall
            m["%s.send.wait_notified_us_mean" % role] = s["wait_notified_ns"]["sum"] / max(1, s["wait_notified_ns"]["n"]) / 1000
            m["%s.send.wait_timeout_time_share" % role] = s["wait_timeout_ns"]["sum"] / 1e9 / wall
            m["%s.send.notify_calls_per_wake" % role] = s["notify_calls"] / max(1, s["notify_woke"])
            m["%s.send.notify_wakes_s" % role] = s["notify_woke"] / wall
        r = count_file(pdir, pid, "recv")
        if r:
            wall = r["block_ns"]["sum"] / 1e9 + r["handle_ns"]["sum"] / 1e9
            m["%s.recv.handle_ns_per_dgram" % role] = r["handle_ns"]["sum"] / max(1, r["batch"]["sum"])
            m["%s.recv.handle_share" % role] = r["handle_ns"]["sum"] / 1e9 / max(wall, 1e-9)
            m["%s.recv.batch_mean" % role] = hist_mean(r["batch"])
            if "watermark_ns" in r and r["watermark_ns"]["n"]:
                w = r["watermark_ns"]
                m["%s.recv.watermark_calls_s" % role] = w["n"] / (r["block_ns"]["sum"] / 1e9 + r["handle_ns"]["sum"] / 1e9)
                m["%s.recv.watermark_max_us" % role] = w["max"] / 1000
                m["%s.recv.watermark_ids_max" % role] = r["watermark_ids"]["max"]
                m["%s.recv.watermark_calls_over_0.5ms" % role] = sum(w["bins"][20:])
                m["%s.recv.watermark_time_share" % role] = w["sum"] / (r["block_ns"]["sum"] + r["handle_ns"]["sum"])
                m["%s.recv.handle_over_0.5ms" % role] = sum(r["handle_ns"]["bins"][20:])
    return m


def collect(out, point):
    pdir = os.path.join(out, point)
    runs = sorted(glob.glob(os.path.join(pdir, "quick", "a", "*", "*", "run.json")))
    results = []
    for rj in runs:
        folder = os.path.dirname(rj)
        m, req, resp = run_metrics(folder, pdir)
        m.update(tap_metrics(pdir, req, resp))
        results.append(m)
    return results


def fmt(v):
    if isinstance(v, float):
        if abs(v) >= 1000:
            return "%.0f" % v
        if abs(v) >= 10:
            return "%.1f" % v
        return "%.3g" % v
    return str(v)


def report(args):
    out = os.path.abspath(args.out)
    document = {}
    for point in args.points.split(","):
        if not os.path.isdir(os.path.join(out, point)):
            continue
        results = collect(out, point)
        if not results:
            continue
        document[point] = results
        keys = []
        for r in results:
            for k in r:
                if k not in keys:
                    keys.append(k)
        print("## %s (%d runs, medians; least .. largest)\n" % (point, len(results)))
        print("| measurement | median | least .. largest |")
        print("| --- | --- | --- |")
        for k in keys:
            vals = [r[k] for r in results if k in r]
            print("| %s | %s | %s .. %s |" % (k, fmt(statistics.median(vals)), fmt(min(vals)), fmt(max(vals))))
        print()
    if args.json:
        with open(args.json, "w", encoding="utf8") as f:
            json.dump(document, f, indent=1, sort_keys=True)
            f.write("\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("build")
    t.add_argument("out")
    t.add_argument("--points", default=",".join(POINTS))
    t.add_argument("--rounds", type=int, default=3)
    t.add_argument("--set", help="the file of points (default: the quick set)")
    r = sub.add_parser("report")
    r.add_argument("out")
    r.add_argument("--points", default=",".join(POINTS))
    r.add_argument("--json", help="the readings of every run, as a document")
    args = ap.parse_args()
    if args.cmd == "take":
        take(args)
    else:
        report(args)


if __name__ == "__main__":
    main()
