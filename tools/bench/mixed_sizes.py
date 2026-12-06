#!/usr/bin/env python3
"""Small requests and large ones in the same queues: the round trip tail of the 4 KiB requests and the rate of the large ones.

The quick set's `mixed` point has the large transfer in a process of its own (a second sender to the responder): the large
message and the small ones are never in one sender's queue there. Here one requester sends 4 KiB requests and, one in
--ratio on average, a request of --large bytes; the responder answers every request with a message of the same size, so
both senders have a large message and small ones to the same peer queued together. Every request is a round trip; the
round trip percentiles are of all requests, the large ones are far below 0.1 % of them, so p99 and p99.9 are those of
the 4 KiB requests that waited for a large message or did not.

  tools/bench/mixed_sizes.py BUILD_A [BUILD_B] [--rounds 5] [--seconds 8] [--ratio 16000] [--large 64MiB] [--transfer-process]

With --transfer-process the large messages are the quick set's shape instead: the requester sends 4 KiB requests only and a third
process sends one large message after another (one open) to the same responder, so the two meet in the responder's socket and
receive thread and never in a sender's queue.

A build is a folder made by tools/builds.py (or any folder holding build/bench-release/src/peer/mdp_peer, or the path of an
mdp_peer). With two builds the rounds are interleaved, A then B. Orientation only: one repeat per round, the host state
(mains power, governor) is recorded and the take stops when mains power is off. Nothing is changed on the host.
"""

import argparse
import glob
import json
import os
import shutil
import socket
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
CPUS = "2,4,6,8"
BLOCK = "4KiB"
CONFIG = "checksum=off;latency_histograms=true;recovery_histograms=true;log_level=warn"
BLOCKS_OF_LARGE = {"64MiB": 64 * 1024 * 1024 // 4096}
BYTES_OF_LARGE = {"64MiB": 64 * 1024 * 1024}


def read(path, default="?"):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


def host_state():
    online = [read(p) for p in sorted(glob.glob("/sys/class/power_supply/*/online"))]
    governors = sorted({read(p) for p in glob.glob("/sys/devices/system/cpu/cpu*/cpufreq/scaling_governor")})
    return {"ac_online": online, "platform_profile": read("/sys/firmware/acpi/platform_profile"), "governors": governors,
            "load": os.getloadavg()}


def peer_of(build):
    if os.path.isfile(build) and os.access(build, os.X_OK):
        return build
    for candidate in (os.path.join(build, "build", "bench-release", "src", "peer", "mdp_peer"),
                      os.path.join(build, "mdp-bench", "build", "bench-release", "src", "peer", "mdp_peer"),
                      os.path.join(build, "src", "peer", "mdp_peer")):
        if os.path.isfile(candidate):
            return candidate
    sys.exit("no mdp_peer in " + build)


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def one_run(peer, seconds, ratio, large, seed, extra_config, workdir, peer_args=(), transfer_process=False):
    port = free_port()
    base = ["setpriv", "--pdeathsig", "KILL", "taskset", "-c", CPUS, peer, "--log-level", "warn", "--quiet", "--block-size", BLOCK,
            "--config", CONFIG + extra_config]
    common = base + ["--pattern", "reqresp", *peer_args]
    resp = common + ["--listen", "127.0.0.1:%d" % port, "--json", os.path.join(workdir, "resp.json"), "--expect-sources", "2" if transfer_process else "1",
                     "--verdicts", os.path.join(workdir, "resp.verdicts.json")]
    size = "4096" if transfer_process else "4096:%d,%s:1" % (ratio, large)
    req = common + ["--listen", "127.0.0.1:0", "--json", os.path.join(workdir, "req.json"), "--dest", "127.0.0.1:%d" % port,
                    "--verdicts", os.path.join(workdir, "req.verdicts.json"),
                    "--size", size, "--duration", "%ds" % seconds, "--warmup", "1s", "--seed",
                    str(seed), "--outstanding", "64"]
    procs = [subprocess.Popen(resp, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)]
    time.sleep(0.5)
    if transfer_process:
        xfer = base + ["--pattern", "uni", *peer_args, "--listen", "127.0.0.1:0", "--json", os.path.join(workdir, "xfer.json"),
                              "--verdicts", os.path.join(workdir, "xfer.verdicts.json"), "--size", str(BYTES_OF_LARGE[large]),
                              "--duration", "%ds" % seconds, "--outstanding", "1", "--seed", str(seed), "--dest", "127.0.0.1:%d" % port]
        procs.append(subprocess.Popen(xfer, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    pq = subprocess.Popen(req, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        pq.wait(timeout=seconds + 120)
        for p in procs:
            p.wait(timeout=60)
    finally:
        for p in [pq, *procs]:
            if p.poll() is None:
                p.kill()
    with open(os.path.join(workdir, "req.json")) as f:
        r = json.load(f)
    window = r["window_s"]
    counters = r["stats"]["counters"]
    if transfer_process:
        with open(os.path.join(workdir, "xfer.json")) as f:
            large_done = json.load(f)["stats"]["counters"]["blocks_sent"] / BLOCKS_OF_LARGE.get(large, 1)
    else:
        large_done = counters["blocks_sent"] / BLOCKS_OF_LARGE.get(large, 1)
    return {"requests_per_s": r["msgs_per_s"], "rtt_p50_us": r["rtt_us_p50"], "rtt_p99_us": r["rtt_us_p99"],
            "rtt_p999_us": r["rtt_us_p999"], "rtt_max_us": r["rtt_us_max"], "payload_gbytes_per_s": r["payload_gbytes_per_s"],
            "large_requests_sent": round(large_done, 1), "window_s": window, "exit_status": r["exit_status"],
            "verification_clean": r["verification_clean"], "cpu_ns_per_request": r["cpu_ns_per_msg"]}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("builds", nargs="+")
    ap.add_argument("--rounds", type=int, default=5)
    ap.add_argument("--seconds", type=int, default=8)
    ap.add_argument("--ratio", type=int, default=16000, help="4 KiB requests per large one, on average")
    ap.add_argument("--large", default="64MiB")
    ap.add_argument("--config", default="", help="library keys added to both peers, ';' first (for a build of one side only: --config-a/--config-b)")
    ap.add_argument("--config-a", default="")
    ap.add_argument("--config-b", default="")
    ap.add_argument("--peer-args", default="", help="more flags of both peers, e.g. --no-verify")
    ap.add_argument("--transfer-process", action="store_true", help="the large messages come from a third process, as in the quick set's mixed point")
    ap.add_argument("--out", help="a JSON file for the rows")
    a = ap.parse_args()
    if len(a.builds) > 2:
        ap.error("one or two builds")
    peers = [peer_of(b) for b in a.builds]
    configs = [a.config + a.config_a, a.config + a.config_b][:len(peers)]
    state = host_state()
    if "1" not in state["ac_online"]:
        sys.exit("mains power is off: not taking anything (%s)" % state)
    print("host before: %s" % json.dumps(state))
    rows = {i: [] for i in range(len(peers))}
    scratch = tempfile.mkdtemp(prefix="mixed_sizes_")
    try:
        for rnd in range(a.rounds):
            for i, (peer, extra) in enumerate(zip(peers, configs)):
                wd = os.path.join(scratch, "r%d_%d" % (rnd, i))
                os.makedirs(wd)
                row = one_run(peer, a.seconds, a.ratio, a.large, rnd + 1, extra, wd, a.peer_args.split(), a.transfer_process)
                rows[i].append(row)
                print("round %d %s: %s" % (rnd + 1, "AB"[i], json.dumps(row)), flush=True)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)
    state_after = host_state()
    print("host after: %s" % json.dumps(state_after))
    metrics = ["requests_per_s", "rtt_p50_us", "rtt_p99_us", "rtt_p999_us", "payload_gbytes_per_s", "large_requests_sent",
               "cpu_ns_per_request"]
    print("\n| metric | " + " | ".join("%s median (min .. max)" % "AB"[i] for i in rows) + (" | B / A |" if len(rows) == 2 else " |"))
    print("| --- | " + " | ".join("---" for _ in rows) + (" | --- |" if len(rows) == 2 else " |"))
    for m in metrics:
        cells, meds = [], []
        for i in rows:
            vals = [r[m] for r in rows[i]]
            meds.append(statistics.median(vals))
            cells.append("%.6g (%.6g .. %.6g)" % (meds[-1], min(vals), max(vals)))
        ratio = " | %.3f |" % (meds[1] / meds[0] if meds[0] else float("nan")) if len(rows) == 2 else " |"
        print("| %s | %s%s" % (m, " | ".join(cells), ratio))
    if a.out:
        with open(a.out, "w") as f:
            json.dump({"builds": a.builds, "rows": rows, "host_before": state, "host_after": state_after,
                       "args": {k: v for k, v in vars(a).items() if k != "out"}}, f, indent=1)


if __name__ == "__main__":
    main()
