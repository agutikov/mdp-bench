#!/usr/bin/env python3
"""large_transfer.py: what the sender's segmentation does to a long message, by the memory the receiver gets for it.

  tools/profile/large_transfer.py BUILD OUT.json [--repeats N] [--workloads NAME,...] [--settings NAME,...]
  tools/profile/large_transfer.py --report OUT.json

BUILD is a build folder of this repository (`tools/builds.py`). A responder, a sender of one long message at a time and, in the workload
`mixed`, a requester with 64 requests of 4 KiB open (the quick set's point `mixed`), on CPUs 2, 4, 6 and 8, for 7 s.

The library has no flow control, so a long message arrives as fast as the sender puts it out and what the receiver cannot take in time is
dropped by its socket. What the receiver can take depends on its memory: a reassembly buffer longer than the allocator keeps (glibc maps
anything above 32 MiB afresh) is faulted in page by page, in 2 MiB pages when the host has them free and in 4 KiB pages when it does not.
The second is made on purpose here with `prctl(PR_SET_THP_DISABLE)` on the responder: it changes that process only.

Settings: `off` (`send_segmentation=false`), `default`, `all` (`send_segmentation_max_message` above every message), and, for a library
with the receiving half, `apart` and `all-apart` (`default` and `all` with `receive_coalescing=false`; named with --settings). With
coalescing the socket's drop counter counts one for a joined message, so the share sent again is the measure of loss across settings. Every
run is listed, the table shows medians. Orientation only: short windows; the host state is in the document and a run is not made off mains power.
"""
import argparse
import ctypes
import json
import os
import socket
import statistics
import subprocess
import sys
import tempfile
import time

CPUS = "2,4,6,8"
PR_SET_THP_DISABLE = 41
# name -> (message length, messages open, with the requester)
WORKLOADS = {
    "mixed-64m": (64 << 20, 1, True),
    "one-4m": (4 << 20, 1, False),
    "one-16m": (16 << 20, 4, False),
    "one-48m": (48 << 20, 1, False),
}
SETTINGS = {"off": "send_segmentation=false", "default": "", "all": "send_segmentation_max_message=1G",
            "apart": "receive_coalescing=false", "all-apart": "send_segmentation_max_message=1G;receive_coalescing=false"}
SENDER_SETTINGS = ("off", "default", "all")


def read(path):
    try:
        with open(path, encoding="utf8") as f:
            return f.read().strip()
    except OSError:
        return "?"


def host():
    return {"ac_online": read("/sys/class/power_supply/ACAD/online"), "profile": read("/sys/firmware/acpi/platform_profile"),
            "governor": read("/sys/devices/system/cpu/cpu2/cpufreq/scaling_governor"), "load": read("/proc/loadavg").split()[:3],
            "thp": read("/sys/kernel/mm/transparent_hugepage/enabled")}


def receive_drops():
    rows = [line.split() for line in read("/proc/net/snmp").splitlines() if line.startswith("Udp:")]
    return int(rows[1][rows[0].index("RcvbufErrors")])


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def run(build, workload, setting, huge_pages):
    size, window, with_requests = WORKLOADS[workload]
    peer = os.path.join(build, "src", "peer", "mdp_peer")
    libc = ctypes.CDLL(None)
    config = ";".join(x for x in ("checksum=off", SETTINGS[setting]) if x)
    with tempfile.TemporaryDirectory() as d:
        def start(name, port, extra, no_huge_pages=False):
            args = ["setpriv", "--pdeathsig", "KILL", "taskset", "-c", CPUS, peer, "--listen", "127.0.0.1:%d" % port,
                    "--json", os.path.join(d, name + ".json"), "--log-level", "warn", "--quiet", "--block-size", "4KiB", "--config", config]
            return subprocess.Popen(args + extra, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    preexec_fn=(lambda: libc.prctl(PR_SET_THP_DISABLE, 1, 0, 0, 0)) if no_huge_pages else None)

        before = receive_drops()
        port = free_port()
        responder = start("resp", port, ["--pattern", "reqresp", "--expect-sources", "2" if with_requests else "1"], not huge_pages)
        time.sleep(0.3)
        senders = []
        dest = ["--dest", "127.0.0.1:%d" % port, "--seed", "1", "--duration", "7s"]
        if with_requests:
            senders.append(start("req", free_port(), ["--pattern", "reqresp", "--size", "4096", "--warmup", "1s", "--outstanding", "64"] + dest))
        senders.append(start("xfer", free_port(), ["--pattern", "uni", "--size", str(size), "--outstanding", str(window)] + dest))
        for p in senders + [responder]:
            p.wait(timeout=90)

        def load(name):
            with open(os.path.join(d, name + ".json"), encoding="utf8") as f:
                return json.load(f)

        x, r = load("xfer"), load("resp")
        counters = x["stats"]["counters"]
        out = {"gbytes_per_s": x["payload_gbytes_per_s"], "data_datagrams": counters["tx_data_packets"],
               "sent_again": counters["retransmissions_data"], "receive_drops": receive_drops() - before,
               "receiver_engine_cpu_s": r["cpu_engine_thread_s"], "sender_engine_cpu_s": x["cpu_engine_thread_s"],
               "exit": [x["exit_status"], r["exit_status"]]}
        if with_requests:
            q = load("req")
            out.update(requests_per_s=q["msgs_per_s"], rtt_p99_us=q["rtt_us_p99"], rtt_p999_us=q["rtt_us_p999"])
    return out


COLUMNS = (("GB/s", "gbytes_per_s", "%.3f"), ("sent again, %", None, "%.2f"), ("dropped by the socket", "receive_drops", "%.0f"),
           ("requests/s", "requests_per_s", "%.0f"), ("round trip p99.9, us", "rtt_p999_us", "%.0f"))


def report(doc):
    lines = ["| workload | receiver's pages | setting | %s |" % " | ".join(c[0] for c in COLUMNS), "| --- " * (3 + len(COLUMNS)) + "|"]
    for cell in doc["cells"]:
        runs = cell["runs"]
        row = [cell["workload"], "2 MiB when free" if cell["huge_pages"] else "4 KiB", cell["setting"]]
        for _, key, fmt in COLUMNS:
            if key is None:
                row.append(fmt % (100 * statistics.median(r["sent_again"] / r["data_datagrams"] for r in runs)))
            else:
                row.append(fmt % statistics.median(r[key] for r in runs) if key in runs[0] else "")
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("args", nargs="+")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--workloads", default=",".join(WORKLOADS))
    ap.add_argument("--settings", default=",".join(SENDER_SETTINGS))
    ap.add_argument("--report", action="store_true")
    a = ap.parse_args()
    if a.report:
        with open(a.args[0], encoding="utf8") as f:
            sys.stdout.write(report(json.load(f)))
        return 0
    build, out = os.path.abspath(a.args[0]), a.args[1]
    tree = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    doc = {"build": os.path.relpath(build, tree), "host_before": host(), "cells": []}
    cells = [{"workload": w, "huge_pages": h, "setting": s, "runs": []}
             for w in a.workloads.split(",") for h in (True, False) for s in a.settings.split(",")]
    for _ in range(a.repeats):          # round by round: a drift is shared by the cells
        for c in cells:
            if read("/sys/class/power_supply/ACAD/online") == "0":
                print("large_transfer: off mains power, stopped", file=sys.stderr)
                return 1
            c["runs"].append(run(build, c["workload"], c["setting"], c["huge_pages"]))
    doc["cells"], doc["host_after"] = cells, host()
    with open(out, "w", encoding="utf8") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    sys.stdout.write(report(doc))
    return 0


if __name__ == "__main__":
    sys.exit(main())
