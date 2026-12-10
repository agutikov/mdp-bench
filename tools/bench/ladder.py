#!/usr/bin/env python3
"""ladder.py: the ladder of raw limits of this host, and the interleaved comparison of two settings of a raw program.

  ladder.py take [--out DIR] [--build DIR] [--rungs LIST] [--seconds S]
        One take of everything the ladder is made of, each cell with the host state before and after it (a take on which mains
        power went offline is thrown away and taken again). Builds what it needs from the committed trees first, so that nothing is
        built while it measures. Writes DIR/ladder.json, DIR/levels.json, DIR/memory.json and DIR/pairs.json (default results/ladder) and the
        profile under results/profiles. The rungs:
          0   raw_mem: copy, read and write of blocks of 64 B, 1 KiB and 4 KiB, in memory and in cache, one thread and the best of 1..7
          m   the memory at 1 KiB and above: copy by 1 to 32 threads at 64 B to 1 MiB, in cache, a pass that reads and one that writes, and what
              limits one thread (raw_mem; the list and the placement: ladder_memory.py). Writes DIR/memory.json
          1a  raw_mmsg: UDP over the loopback, sendmmsg/recvmmsg, one sender and one receiver thread, and 1..4 senders x 1..3 receivers
          1b  raw_tcp: the same on a stream
          1s  raw_sctp: the same on an SCTP association (message boundaries kept)
          1i  iperf2 and iperf3 (TCP, SCTP), the same sizes: separate evidence, held to no verdict of the suite
          2   udp_mmsg and tcp_framed as they are, and udp_mmsg --batch 1
          k   the levels at 1 KiB, three rounds, one set of conditions: raw UDP and the others, raw_mdp, mdp_calls, mdp_peer,
              and mdp_peer at 4 KiB (the list and the conditions: ladder_levels.py)
          e   the examples of the library (echo, stream, blockfile) as they are at a revision: ladder_examples.py; examples.json, by side
          p   the totals of many one-way pairs and of many senders into one receiver (tools/profile/probe_pairs.py)
          f   where the library's time goes at one way 1 KiB, consuming: a profile (tools/profile/profile.py) and the waits for
              mutexes and kernel calls (tools/profile/send_side.py)
  ladder.py ab PROGRAM --a "ARGS" --b "ARGS" [--rounds N] [--metric PATH ...] [--build-b DIR] [--out FILE]
        Rounds of two settings of raw_mmsg, raw_tcp, raw_sctp, udp_mmsg, tcp_framed or sctp_msg (ARGS is the command line after the program), one after the other, the
        order flipping every round; the delta of the medians, the ratios within the pairs and their spread. With the same ARGS on both
        sides it is the self-against-self take that gives the threshold: twice the largest spread seen.
  ladder.py audit [--only NAMES] [--sizes LIST]    the rows of ladder_audit.toml, each against its base at every size, into results/ladder/audit
  ladder.py audit-report                           the table of those files, the verdict of each against the threshold of its base
  ladder.py show FILE      the one-line figures of a take or of an ab file

Orientation only: short windows; one run a cell for rungs 0 to 2, three for k. The programs are looked for in --build (default
build/bench-release).
"""
import argparse
import json
import os
import re
import shlex
import shutil
import signal
import socket
import statistics
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
from lib import hostenv  # noqa: E402
import iperf  # noqa: E402
import ladder_levels  # noqa: E402
import ladder_memory  # noqa: E402
import ladder_examples  # noqa: E402

SIZES = (64, 1024, 4096)
SEND_CPUS = [2, 6, 8, 10]          # performance cores, no two siblings, not CPU 0 (interrupts); one sender and one receiver
RECV_CPUS = [4, 12, 14]            # are on CPUs 2 and 4, as in every other cell of the ladder
ALL_CPUS = SEND_CPUS + RECV_CPUS
LOCAL = "127.0.0.1"
SPREAD_FACTOR = 2.0                # the keep threshold: this many times the largest spread of the pair ratios of a setting against itself
PROFILE = "oneway_1k_consume_window4096_defaults"   # of tools/profile/configs_1k.toml
TAP_POINT = "consume-4096"                          # of tools/profile/probe_1k.toml: the same point, for the waits
NO_HISTOGRAMS = "latency_histograms=false;recovery_histograms=false"
QUIET_SHARE = 0.10                 # a cell of the levels waits while more than this of its CPUs is busy with something else


class PowerLost(Exception):
    """Mains power went offline during a take: the take is discarded."""


# ------------------------------------------------------------------------------------------------------------ host state

def ac_online():
    state = hostenv.power_state(ALL_CPUS)
    return state["ac_online"] is True


def host_state():
    s = hostenv.power_state(ALL_CPUS)
    s["load"] = hostenv.load_average()
    s["time"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    return s


def fingerprint():
    def sh(cmd):
        return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()
    return {"kernel": sh("uname -srm"), "cpu": sh("lscpu | sed -n 's/^Model name: *//p'"), "iperf": iperf.find()[1] if shutil_which("iperf") else None,
            "iperf3": sh("iperf3 --version | head -1") if shutil_which("iperf3") else None, "sctp": sh("cat /proc/sys/net/sctp/max_burst /proc/sys/net/sctp/sctp_mem 2>/dev/null | tr '\\n' ' '"),
            "rmem_max": sh("cat /proc/sys/net/core/rmem_max"), "wmem_max": sh("cat /proc/sys/net/core/wmem_max"),
            "send_cpus": SEND_CPUS, "recv_cpus": RECV_CPUS, "state": host_state()}


def shutil_which(name):
    return shutil.which(name)


def sctp_stalled(result):
    return isinstance(result, dict) and result.get("sctp_stack", {}).get("t3_expireds", 0) > 0


def median_of_three(label, fn):
    """Three runs of a cell whose result is bimodal: the one with the median received rate, and the received rates of all three in `runs`."""
    cells = [measured("%s run %d" % (label, i + 1), fn) for i in range(3)]
    cells.sort(key=lambda c: c["result"]["received_per_s"])
    best = dict(cells[1])
    best["runs"] = [c["result"]["received_per_s"] for c in cells]
    return best


def wait_for_quiet(tries=10):
    """The busy share of the CPUs of the ladder just before a cell, waited for while it is above QUIET_SHARE."""
    share = None
    for _ in range(tries):
        share = hostenv.busy_share(ALL_CPUS, 0.3)
        if share is None or share <= QUIET_SHARE:
            break
        time.sleep(2)
    return share


def measured(label, fn, attempts=4, log=sys.stderr):
    """fn() -> result, taken with the host state read before and after; thrown away and taken again when mains power was offline."""
    discarded = []
    for attempt in range(1, attempts + 1):
        before = host_state()
        if not before["ac_online"]:
            discarded.append({"attempt": attempt, "why": "mains power offline before"})
            time.sleep(5)
            continue
        result = fn()
        after = host_state()
        if not after["ac_online"]:
            discarded.append({"attempt": attempt, "why": "mains power went offline during the take"})
            print("ladder: %s: discarded (mains power offline), taking again" % label, file=log)
            continue
        extra = []
        if sctp_stalled(result):
            # an SCTP retransmission timer ran out inside the run: the window holds a stall of the timer's length, not the rate of the path
            if attempt < attempts:
                discarded.append({"attempt": attempt, "why": "an SCTP retransmission timer expired in the run"})
                print("ladder: %s: discarded (SCTP retransmission timer expired), taking again" % label, file=log)
                continue
            extra = ["an SCTP retransmission timer expired in this cell (a stall in the window)"]
        return {"label": label, "result": result, "before": before, "after": after, "attempts": attempt, "discarded": discarded,
                "orientation_only": before["orientation_only"] or after["orientation_only"] or bool(extra), "reasons": sorted(set(before["reasons"] + after["reasons"] + extra))}
    raise PowerLost("%s: mains power offline in %d attempts" % (label, attempts))


# ------------------------------------------------------------------------------------------------------------ the programs

class Programs:
    def __init__(self, build):
        self.build = build

    def path(self, name):
        for sub in ("tools/bench", "src/peer"):
            p = os.path.join(self.build, sub, name)
            if os.path.exists(p):
                return p
        raise SystemExit("ladder: %s is not in %s (build it: ninja -C %s)" % (name, self.build, self.build))


def cpu_arg(cpus, n):
    return ",".join(str(c) for c in cpus[:n])


def run_raw(exe, args, timeout=300):
    p = subprocess.run([exe] + [str(a) for a in args], capture_output=True, text=True, timeout=timeout)
    if p.returncode != 0:
        raise RuntimeError("%s %s exited %d: %s" % (os.path.basename(exe), " ".join(map(str, args)), p.returncode, p.stderr.strip()[:300]))
    return json.loads(p.stdout)


def busy_cpus(cpus):
    """The sums of /proc/stat of `cpus`: (busy ticks, all ticks)."""
    want = set(cpus)
    busy = total = 0
    with open("/proc/stat") as f:
        for line in f:
            m = re.match(r"cpu(\d+) (.*)", line)
            if not m or int(m.group(1)) not in want:
                continue
            v = [int(x) for x in m.group(2).split()]
            idle = v[3] + (v[4] if len(v) > 4 else 0)
            tot = sum(v[:8])
            busy += tot - idle
            total += tot
    return busy, total


def free_port():
    s = socket.socket()
    s.bind((LOCAL, 0))
    p = s.getsockname()[1]
    s.close()
    return p


def busy_window(t0, start_s, end_s, **sets):
    """Sleeps to t0 + start_s, samples the busy time of each set of CPUs, sleeps to t0 + end_s, samples again: {name: busy cores}."""
    time.sleep(max(0.0, t0 + start_s - time.time()))
    first = {n: busy_cpus(c)[0] for n, c in sets.items()}
    w0 = time.time()
    time.sleep(max(0.0, t0 + end_s - time.time()))
    last = {n: busy_cpus(c)[0] for n, c in sets.items()}
    w1 = time.time()
    hz = os.sysconf("SC_CLK_TCK")
    return {n: (last[n] - first[n]) / hz / (w1 - w0) for n in sets}


# ------------------------------------------------------------------------------------------------------------ one run of each program

def mem_run(progs, mode, size, threads, pool, seconds):
    cpus = cpu_arg(ALL_CPUS, threads)
    return run_raw(progs.path("raw_mem"), [mode, "--size", size, "--pool", pool, "--threads", threads, "--cpus", cpus, "--duration", "%gs" % seconds,
                                           "--warmup", "0.5s"])


def mmsg_args(size, senders, receivers, extra=(), seconds=2.0):
    return (["--iov", size, "--send-threads", senders, "--recv-threads", receivers, "--send-cpus", cpu_arg(SEND_CPUS, senders),
             "--recv-cpus", cpu_arg(RECV_CPUS, receivers), "--duration", "%gs" % seconds, "--warmup", "0.5s", "--linger", "100ms"] + list(extra))


def tcp_args(size, senders, receivers, extra=(), seconds=2.0):
    """The same window and pins for the stream programs and raw_sctp, which have no --linger (nothing is lost on a stream or an association)."""
    args = mmsg_args(size, senders, receivers, extra, seconds)
    i = args.index("--linger")
    return args[:i] + args[i + 2:]


def iperf_run(proto, size, seconds, threads=1):
    """iperf2 over the loopback, a client of `threads` streams on the sender CPUs and a server on the first receiver CPU; the whole run (iperf has
    no warm-up), the server's count of what arrived. Not held to any verdict of the suite."""
    path, _ = iperf.find()
    port = free_port()
    srv_cmd = ["taskset", "-c", str(RECV_CPUS[0]), path, "-s", "-p", str(port), "-y", "C", "-f", "B", "-B", LOCAL, "-l", str(size if proto == "udp" else 65536)]
    cli_cmd = ["taskset", "-c", cpu_arg(SEND_CPUS, threads), path, "-c", LOCAL, "-p", str(port), "-y", "C", "-f", "B", "-l", str(size), "-t", "%g" % seconds,
               "-P", str(threads)]
    if proto == "udp":
        srv_cmd.append("-u")
        cli_cmd += ["-u", "-b", "100G"]
    else:
        cli_cmd.append("-N")
    srv = subprocess.Popen(srv_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(0.5)
    t0 = time.time()
    cli = subprocess.Popen(cli_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    busy = busy_window(t0, 1.0, seconds - 0.5, send=SEND_CPUS[:threads], recv=[RECV_CPUS[0]])
    cout, cerr = cli.communicate(timeout=seconds + 30)
    time.sleep(0.5)
    srv.terminate()
    sout, serr = srv.communicate(timeout=30)

    def whole(text):
        lines = [l for l in iperf.parse_csv(text) if l["start_s"] == 0.0]
        streams = [l for l in lines if l["id"] >= 0]
        return streams or lines
    c, sv = whole(cout), whole(sout)
    dur = max([l["end_s"] for l in sv] or [seconds])
    cdur = max([l["end_s"] for l in c] or [seconds])
    out = {"command_client": cli_cmd[2:], "command_server": srv_cmd[2:], "streams": threads, "seconds": seconds, "client_lines": c, "server_lines": sv,
           "send_busy_cores": busy["send"], "recv_busy_cores": busy["recv"], "stderr": (cerr + serr).strip()[:300]}
    if proto == "udp":
        out["received_per_s"] = sum(l["total"] - l["lost"] for l in sv if "total" in l) / dur
        out["lost"] = sum(l["lost"] for l in sv if "lost" in l)
        out["sent_per_s"] = sum(l["bytes"] for l in c) / size / cdur
        out["received_gbytes_per_s"] = out["received_per_s"] * size / 1e9
    else:
        out["received_per_s"] = sum(l["bytes"] for l in sv) / size / dur
        out["sent_per_s"] = sum(l["bytes"] for l in c) / size / cdur
        out["received_gbytes_per_s"] = sum(l["bytes"] for l in sv) / dur / 1e9
    return out


def iperf3_run(proto, size, seconds, threads=1, window=None):
    """iperf3 over the loopback (TCP or SCTP, one message of `size` bytes per write, `threads` parallel streams on the sender CPUs, the server on the
    first receiver CPU, its JSON). The client's document carries what the server received. Not held to any verdict of the suite."""
    path = shutil_which("iperf3")
    if path is None:
        raise RuntimeError("no iperf3 in PATH")
    port = free_port()
    srv_cmd = ["taskset", "-c", str(RECV_CPUS[0]), path, "-s", "-1", "-p", str(port), "-B", LOCAL, "-J"]
    cli_cmd = ["taskset", "-c", cpu_arg(SEND_CPUS, threads), path, "-c", LOCAL, "-p", str(port), "-J", "-l", str(size), "-t", "%g" % seconds, "-P", str(threads), "-O", "0"]
    if proto == "sctp":
        cli_cmd.append("--sctp")  # no -N: iperf3's own setting, the stack bundles (the raw program's default too)
    else:
        cli_cmd.append("-N")
    if window:
        cli_cmd += ["-w", window]
    srv = subprocess.Popen(srv_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    time.sleep(0.5)
    t0 = time.time()
    cli = subprocess.Popen(cli_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    busy = busy_window(t0, 1.0, seconds - 0.5, send=SEND_CPUS[:threads], recv=[RECV_CPUS[0]])
    cout, cerr = cli.communicate(timeout=seconds + 30)
    try:
        srv.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        srv.terminate()
        srv.communicate(timeout=10)
    doc = json.loads(cout) if cout.strip() else {}
    if "error" in doc or "end" not in doc:
        raise RuntimeError("iperf3 %s failed: %s" % (proto, (doc.get("error") or cerr).strip()[:200]))
    end = doc["end"]
    got, sent = end["sum_received"], end["sum_sent"]
    return {"command_client": cli_cmd[2:], "command_server": srv_cmd[2:], "version": doc.get("start", {}).get("version"), "streams": threads, "seconds": seconds,
            "received_per_s": got["bytes"] / size / got["seconds"], "sent_per_s": sent["bytes"] / size / sent["seconds"],
            "received_gbytes_per_s": got["bytes"] / got["seconds"] / 1e9, "send_busy_cores": busy["send"], "recv_busy_cores": busy["recv"],
            "cpu_utilization_percent": end.get("cpu_utilization_percent"), "retransmits": sent.get("retransmits")}


def counted(fn, tries=3):
    """An iperf run whose server printed no report (it was stopped before it wrote it) is run again; a run is never given a number it did not count."""
    for _ in range(tries):
        r = fn()
        if r["received_per_s"] > 0:
            return r
    raise RuntimeError("iperf counted nothing in %d runs: %s" % (tries, r.get("stderr", "")))


def pair_run(progs, name, args_tx, args_rx, size, seconds, extra_tx=(), extra_rx=()):
    """udp_mmsg or tcp_framed: a receiver and a sender process pinned to one CPU each, as the suite starts them; the rate is the receiver's
    (the delivered messages), the busy share of the two CPUs is read from /proc/stat inside the window."""
    exe = progs.path(name)
    port = free_port()
    d = tempfile.mkdtemp(prefix="ladder_")
    rx_json, tx_json = os.path.join(d, "rx.json"), os.path.join(d, "tx.json")
    rx = subprocess.Popen([exe, "--listen", "%s:%d" % (LOCAL, port), "--expect-sources", "1", "--quiet", "--json", rx_json, "--cpu", str(RECV_CPUS[0]),
                           "--profile", "iops"] + list(extra_rx) + list(args_rx), stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    time.sleep(0.4)
    t0 = time.time()
    warm = 1.0
    tx = subprocess.Popen([exe, "--dest", "%s:%d" % (LOCAL, port), "--quiet", "--json", tx_json, "--cpu", str(SEND_CPUS[0]), "--profile", "iops",
                           "--size", str(size), "--duration", "%gs" % (seconds + warm), "--warmup", "%gs" % warm] + list(extra_tx) + list(args_tx),
                          stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    busy = busy_window(t0, warm + 0.3, warm + seconds - 0.3, send=[SEND_CPUS[0]], recv=[RECV_CPUS[0]])
    tx.communicate(timeout=seconds + 60)
    try:
        rx.communicate(timeout=3)
    except subprocess.TimeoutExpired:
        # the stream is not complete (datagrams were lost, so the receiver waits for what never comes): it is stopped, and writes what it has
        rx.send_signal(signal.SIGINT)
        rx.communicate(timeout=60)
    rxd, txd = json.load(open(rx_json)), json.load(open(tx_json))
    return {"command": [os.path.basename(exe)] + list(args_tx) + ["--size", str(size)], "rate_received": rxd["msgs_per_s"], "rate_sent": txd["msgs_per_s"],
            "gbytes_received": rxd["payload_gbytes_per_s"], "lost": max(0, txd["tx_messages"] - rxd["rx_messages"]), "verify": txd["verify"],
            "send_busy_cores": busy["send"], "recv_busy_cores": busy["recv"], "exit": [tx.returncode, rx.returncode]}


# ------------------------------------------------------------------------------------------------------------ the take

def take_rungs(progs, rungs, seconds, log=sys.stderr, checkpoint=None):
    out = {"schema": 1, "fingerprint": fingerprint(), "sizes": list(SIZES), "seconds": seconds}

    def say(msg):
        print("ladder: " + msg, file=log)
        log.flush()
        if checkpoint:
            checkpoint(out)  # what is taken so far, so that a crash of a later cell does not lose the hour before it

    if "0" in rungs:
        out["rung0"] = {}
        for size in SIZES:
            cell = {}
            say("rung 0, %d B" % size)
            cell["memory_1"] = measured("rung0 memory copy %d 1" % size, lambda: mem_run(progs, "copy", size, 1, "256MiB", seconds))
            cell["memory_threads"] = {}
            for t in (2, 4, 7):
                cell["memory_threads"][str(t)] = measured("rung0 memory copy %d %d" % (size, t), lambda t=t: mem_run(progs, "copy", size, t, "256MiB", seconds))
            cell["cache_1"] = measured("rung0 cache copy %d 1" % size, lambda: mem_run(progs, "copy", size, 1, "128KiB", seconds))
            out["rung0"][str(size)] = cell
    for rung, exe, argsf, grid in (("1a", "raw_mmsg", mmsg_args, True), ("1b", "raw_tcp", tcp_args, True), ("1s", "raw_sctp", tcp_args, True)):
        if rung not in rungs:
            continue
        out["rung" + rung] = {}
        for size in SIZES:
            say("rung %s, %d B" % (rung, size))
            cell = {"spin": measured("rung%s %d spin 1x1" % (rung, size), lambda: run_raw(progs.path(exe), argsf(size, 1, 1, seconds=seconds))),
                    "wait": measured("rung%s %d wait 1x1" % (rung, size), lambda: run_raw(progs.path(exe), argsf(size, 1, 1, ["--recv-wait", "wait"], seconds=seconds))),
                    "spin_batch1": measured("rung%s %d spin 1x1 batch 1" % (rung, size), lambda: run_raw(progs.path(exe), argsf(size, 1, 1, ["--batch", "1"], seconds=seconds))),
                    "wait_batch1": measured("rung%s %d wait 1x1 batch 1" % (rung, size), lambda: run_raw(progs.path(exe), argsf(size, 1, 1, ["--batch", "1", "--recv-wait", "wait"], seconds=seconds))),
                    "grid": {}}
            if rung == "1b":  # one write a message with the reader woken once a block is queued (SO_RCVLOWAT): what the audit found for a stream written a message at a time
                cell["wait_batch1_lowat"] = measured("rung1b %d wait 1x1 batch 1 lowat" % size, lambda: run_raw(
                    progs.path(exe), argsf(size, 1, 1, ["--batch", "1", "--recv-wait", "wait", "--rcvlowat", "64KiB"], seconds=seconds)))
            if rung == "1a":  # the kernel's own batching of datagrams, a line of its own: eight datagrams a message, optionally coalesced at the receiver
                for name, extra in (("gso", ["--gso", str(size)]), ("gso_gro", ["--gso", str(size), "--gro"])):
                    args = mmsg_args(size * 8, 1, 1, ["--batch", "4"] + extra, seconds=seconds)
                    cell[name] = measured("rung%s %d %s 1x1" % (rung, size, name), lambda args=args: run_raw(progs.path(exe), args))
            for s in (1, 2, 3, 4):
                for r in (1, 2, 3):
                    cell["grid"]["%dx%d" % (s, r)] = measured("rung%s %d grid %dx%d" % (rung, size, s, r),
                                                              lambda s=s, r=r: run_raw(progs.path(exe), argsf(size, s, r, seconds=seconds)))
            out["rung" + rung][str(size)] = cell
    if "1i" in rungs:
        out["rung1i"] = {}
        for size in SIZES:
            say("rung 1i, %d B" % size)
            # a loopback TCP run of one write per message is bimodal (the evaluation page), so the TCP cells are three runs, the median kept and every run listed
            cell = {"tcp": median_of_three("rung1i tcp %d" % size, lambda: counted(lambda: iperf_run("tcp", size, seconds + 1.5))),
                    "udp": measured("rung1i udp %d" % size, lambda: counted(lambda: iperf_run("udp", size, seconds + 1.5)))}
            # SCTP twice: with the window of the raw program (-w 4M) and with iperf3's own defaults, which at the kernel's buffers stall on this host (the evaluation page)
            cell["iperf3_tcp"] = median_of_three("rung1i iperf3_tcp %d" % size, lambda: counted(lambda: iperf3_run("tcp", size, seconds + 1.5)))
            for key, proto, window in (("iperf3_sctp", "sctp", "4M"), ("iperf3_sctp_default", "sctp", None)):
                cell[key] = measured("rung1i %s %d" % (key, size), lambda proto=proto, window=window: counted(lambda: iperf3_run(proto, size, seconds + 1.5, window=window)))
            out["rung1i"][str(size)] = cell
    if "2" in rungs:
        out["rung2"] = {}
        for size in SIZES:
            say("rung 2, %d B" % size)
            out["rung2"][str(size)] = {
                "udp_mmsg": measured("rung2 udp_mmsg %d" % size, lambda: pair_run(progs, "udp_mmsg", ["--batch", "32", "--chunk", str(size)], [], size, seconds,
                                                                                   extra_rx=["--batch", "32", "--chunk", str(size)])),
                "udp_raw": measured("rung2 udp_raw %d" % size, lambda: pair_run(progs, "udp_mmsg", ["--batch", "1", "--chunk", str(size)], [], size, seconds,
                                                                                 extra_rx=["--batch", "1", "--chunk", str(size)])),
                "tcp_framed": measured("rung2 tcp_framed %d" % size, lambda: pair_run(progs, "tcp_framed", [], [], size, seconds)),
            }
    return out


def git(tree, *args):
    return subprocess.run(["git", "-C", tree] + list(args), capture_output=True, text=True, check=True).stdout.strip()


def mdp_source():
    return subprocess.run([os.path.join(ROOT, "tools", "mdp_tree.py"), "source"], capture_output=True, text=True, check=True).stdout.strip()


def shell(argv, **kw):
    """Runs a tool of the take with its output on the terminal; a failure ends the take."""
    print("ladder: " + " ".join(os.path.relpath(a, ROOT) if a.startswith(ROOT) else a for a in argv), file=sys.stderr, flush=True)
    status = subprocess.run(argv, cwd=ROOT, **kw).returncode
    if status != 0:
        raise SystemExit("ladder: %s ended with status %d" % (os.path.basename(argv[0]), status))


def revisions(allow_dirty=False):
    """{"mdp": commit, "bench": commit} of the trees a take is built from: with no changed tracked file."""
    out = {}
    for name, tree in (("mdp", mdp_source()), ("bench", ROOT)):
        changed = git(tree, "status", "--porcelain", "--untracked-files=no")
        if changed and not allow_dirty:
            raise SystemExit("ladder: %s has changed tracked files; a take is of committed trees:\n%s" % (name, changed))
        out[name] = git(tree, "rev-parse", "HEAD") + ("+changed" if changed else "")
    return out


def prepare(args, rungs, revs):
    """Every build the take needs, made before it measures anything: {name: build folder}."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import builds as side
    shell([os.path.join(ROOT, "tools", "bench_build.sh")], stdout=subprocess.DEVNULL)
    shell(["ninja", "-C", args.build], stdout=subprocess.DEVNULL)
    out = {"main": os.path.abspath(args.build)}
    if not {"k", "f"} & set(rungs):
        return out
    mdp_rev, bench_rev = revs["mdp"].split("+")[0], revs["bench"].split("+")[0]
    tag = "ladder-%s-%s" % (mdp_rev[:8], bench_rev[:8])
    sides = {"jemalloc": {"bench_options": ["allocator=jemalloc"]}, "tcmalloc": {"bench_options": ["allocator=tcmalloc"]},
             "mimalloc": {"bench_options": ["allocator=mimalloc"]}, "map": {"mdp_options": ["sender_window=map"]},
             "probe": {"mdp_rev": "experiment/profile-probes"}}
    wanted = set(args.only.split(",")) if args.only else None
    for name, how in sides.items() if "k" in rungs else ():
        if name == "probe" and wanted is not None and "probe" not in wanted:
            continue  # a library of an older shape: built only for the probe cases, which the bench peer is not always written for
        print("ladder: build %s" % name, file=sys.stderr, flush=True)
        out[name] = side.make("%s-%s" % (tag, name), how.get("mdp_rev", mdp_rev), bench_rev, mdp_options=how.get("mdp_options", ()),
                              bench_options=how.get("bench_options", ()))
    if "k" in rungs:
        shell(["ninja", "-C", out["tcmalloc"], "tools/mdp_calls/mdp_calls"], stdout=subprocess.DEVNULL)
    if "f" in rungs:
        shell([os.path.join(ROOT, "tools", "bench_build.sh")], stdout=subprocess.DEVNULL, env=dict(os.environ, BENCH_CPP_ARGS="-g"))
        nohist = os.path.join(ROOT, "build", "sides", tag + "-nohist")
        shutil.rmtree(nohist, ignore_errors=True)
        out["nohist"] = side.config(tag + "-nohist", out["main"], NO_HISTOGRAMS)
    return out


def write(path, doc):
    with open(path, "w") as f:
        json.dump(doc, f, indent=1, sort_keys=True)
        f.write("\n")


def take_profile(folders):
    """The waits first (their runs are kept in runs/, which is not committed), then the profile, published, with the waits beside it.
    The runs of the waits are the quick runner's, which counts only runs of a tree with no changed tracked file: this is taken before
    anything of the take is written."""
    tap = os.path.join(ROOT, "runs", "ladder-tap")
    published = os.path.join(ROOT, "results", "profiles", PROFILE)
    shutil.rmtree(tap, ignore_errors=True)
    tools = os.path.join(ROOT, "tools", "profile")
    shell([sys.executable, os.path.join(tools, "send_side.py"), "take", folders["nohist"], tap, "--set", os.path.join(tools, "probe_1k.toml"),
           "--points", TAP_POINT, "--rounds", "3"])
    shell([sys.executable, os.path.join(tools, "profile.py"), "run", PROFILE, "--configs", os.path.join(tools, "configs_1k.toml"),
           "--out", os.path.join("runs", "profiles", PROFILE), "--force", "--publish", os.path.join("results", "profiles", PROFILE)])
    shell([sys.executable, os.path.join(tools, "send_side.py"), "report", tap, "--points", TAP_POINT, "--json", os.path.join(published, "tap.json")],
          stdout=subprocess.DEVNULL)


def take_examples(args, revs):
    """Rung e: the examples of the library at revisions (sides, NAME=REVISION), interleaved, `rounds` times each, merged into
    examples.json by side and case."""
    only = set(args.only.split(",")) if args.only else None
    builds, commits = [], {}
    for given in args.examples_side:
        side, _, rev = given.partition("=")
        if args.examples_build:
            folder, commit = os.path.abspath(args.examples_build), git(mdp_source(), "rev-parse", "HEAD") + "+changed"
        else:
            folder, commit = ladder_examples.build(side, rev or "HEAD", sys.modules[__name__])
        builds.append((side, folder))
        commits[side] = {"mdp": commit}
    path = os.path.join(args.out, "examples.json")
    doc = json.load(open(path)) if os.path.exists(path) else {"schema": 1, "cases": [], "sides": {}}
    rows = ladder_examples.take(builds, args.rounds, sys.modules[__name__], only=only)
    for (key, side), counted in ladder_examples.take_allocations(builds, sys.modules[__name__], only=only).items():
        next(c for c in rows if c["key"] == key and c["side"] == side)["allocations"] = counted
    doc.update({"fingerprint": fingerprint(), "rounds": args.rounds, "bench": revs["bench"], "placement": ladder_examples.placement()})
    doc["sides"].update(commits)
    fresh = {(c["key"], c["side"]): c for c in rows}
    doc["cases"] = [fresh.pop((c["key"], c["side"]), c) for c in doc["cases"]] + list(fresh.values())
    write(path, doc)
    print(path)


def take_main(args):
    rungs = args.rungs.split(",")
    if not args.examples_side:
        args.examples_side = ["after=HEAD"]
    os.makedirs(args.out, exist_ok=True)
    revs = revisions(args.allow_dirty)
    folders = prepare(args, rungs, revs)
    progs = Programs(folders["main"])
    if "f" in rungs:
        take_profile(folders)

    def checkpoint(name):
        return lambda partial: write(os.path.join(args.out, name + ".partial.json"), partial)

    def finish(name, doc):
        write(os.path.join(args.out, name + ".json"), doc)
        partial = os.path.join(args.out, name + ".partial.json")
        if os.path.exists(partial):
            os.remove(partial)
        print(os.path.join(args.out, name + ".json"))

    if {"0", "1a", "1b", "1s", "1i", "2"} & set(rungs):
        doc = take_rungs(progs, rungs, args.seconds, checkpoint=checkpoint("ladder"))
        doc["revisions"] = revs
        path = os.path.join(args.out, "ladder.json")
        if os.path.exists(path) and args.merge:
            old = json.load(open(path))
            old.update(doc)
            doc = old
        finish("ladder", doc)
    if "m" in rungs:
        doc = ladder_memory.take(progs, sys.modules[__name__], rounds=args.rounds, checkpoint=checkpoint("memory"))
        doc["revisions"] = revs
        finish("memory", doc)
    if "k" in rungs:
        only = set(args.only.split(",")) if args.only else None
        print_of = fingerprint()
        doc = ladder_levels.take(folders, sys.modules[__name__], rounds=args.rounds, only=only, checkpoint=checkpoint("levels"))
        doc["fingerprint"], doc["revisions"] = print_of, revs
        doc["revisions"]["probe"] = git(mdp_source(), "rev-parse", "experiment/profile-probes")
        doc["state_end"] = host_state()
        path = os.path.join(args.out, "levels.json")
        if only and os.path.exists(path) and args.merge:
            old = json.load(open(path))
            fresh = {c["key"]: c for c in doc["cases"]}
            old["cases"] = [fresh.pop(c["key"], c) for c in old["cases"]] + list(fresh.values())
            if "idle" in doc:
                old["idle"] = doc["idle"]
            old["kept_from"] = old.get("kept_from") or old["revisions"]  # the revisions of the cases that this take did not redo
            old["revisions"] = doc["revisions"]
            doc = old
        finish("levels", doc)
    if "e" in rungs:
        take_examples(args, revs)
    if "p" in rungs:
        shell([sys.executable, os.path.join(ROOT, "tools", "profile", "probe_pairs.py"), progs.path("mdp_peer"), "--rounds", "3",
               "--config", "checksum=off", "--json", os.path.join(args.out, "pairs.json")], stdout=subprocess.DEVNULL)
    return 0


# ------------------------------------------------------------------------------------------------------------ interleaved comparison

def path_get(d, path):
    for k in path.split("."):
        d = d[int(k)] if isinstance(d, list) else d[k]
    return d


DEFAULT_METRICS = {"raw_mmsg": ["rates.recv_datagrams_per_s", "cpu_busy.send.busy_cores"], "raw_tcp": ["rates.recv_messages_per_s", "cpu_busy.send.busy_cores"],
                   "raw_sctp": ["rates.recv_messages_per_s", "cpu_busy.send.busy_cores"],
                   "udp_mmsg": ["rate_received", "send_busy_cores"], "tcp_framed": ["rate_received", "send_busy_cores"],
                   "sctp_msg": ["rate_received", "send_busy_cores"]}


def run_variant(progs, program, args, seconds):
    argv = shlex.split(args)
    if program in ("raw_mmsg", "raw_tcp", "raw_sctp"):
        return run_raw(progs.path(program), argv)
    # a pair: "--size N" and the rest are given in ARGS; both processes get the flags that are not about sending
    size = int(argv[argv.index("--size") + 1]) if "--size" in argv else 1024
    rest = [a for i, a in enumerate(argv) if a != "--size" and (i == 0 or argv[i - 1] != "--size")]
    return pair_run(progs, program, rest, [], size, seconds, extra_rx=rest)


def median(v):
    return statistics.median(v)


def ab_run(progs, program, a_args, b_args, rounds, seconds, metrics=None, log=sys.stderr, progs_b=None):
    """Rounds of two settings, the order flipping every round: {rounds, summary per metric, threshold_percent}."""
    metrics = metrics or DEFAULT_METRICS[program]
    rows = []
    for r in range(rounds):
        order = ("a", "b") if r % 2 == 0 else ("b", "a")
        got = {}
        for side in order:
            line = a_args if side == "a" else b_args
            who = progs_b if (side == "b" and progs_b is not None) else progs
            got[side] = measured("ab %s round %d %s" % (program, r + 1, side), lambda line=line, who=who: run_variant(who, program, line, seconds))
        row = {"round": r + 1, "order": "".join(order), "a": {k: path_get(got["a"]["result"], k) for k in metrics},
               "b": {k: path_get(got["b"]["result"], k) for k in metrics}, "lost": {s_: got[s_]["result"].get("lost") for s_ in "ab"},
               "loss_percent": {s_: loss_percent(got[s_]["result"]) for s_ in "ab"},
               "orientation_reasons": sorted(set(got["a"]["reasons"] + got["b"]["reasons"])), "discarded": got["a"]["discarded"] + got["b"]["discarded"]}
        rows.append(row)
        print("round %d (%s): %s" % (r + 1, row["order"], " | ".join("%s a=%.4g b=%.4g" % (k, row["a"][k], row["b"][k]) for k in metrics)), file=log)
    summary = {}
    for k in metrics:
        a = [x["a"][k] for x in rows]
        b = [x["b"][k] for x in rows]
        ratios = [y / x for x, y in zip(a, b) if x]
        summary[k] = {"a_median": median(a), "b_median": median(b), "delta_percent": (median(b) / median(a) - 1) * 100 if median(a) else None,
                      "ratio_least": min(ratios), "ratio_largest": max(ratios), "pair_spread_percent": (max(ratios) - min(ratios)) * 100,
                      "a_spread_percent": (max(a) - min(a)) / median(a) * 100, "rounds": len(a)}
    return {"schema": 1, "program": program, "a": a_args, "b": b_args, "rounds": rows, "summary": summary, "metrics": metrics, "seconds": seconds,
            "self": a_args == b_args, "threshold_percent": {k: SPREAD_FACTOR * v["pair_spread_percent"] for k, v in summary.items()},
            "loss_percent_median": {s_: median([x["loss_percent"][s_] for x in rows]) for s_ in "ab"}}


def loss_percent(result):
    """Of the datagrams the sender put in the window, those the receiver did not count (a pair of processes: of the messages sent)."""
    if "window" in result:
        sent = result["window"].get("send_datagrams") or 0
        return 100.0 * result.get("lost_in_window", 0) / sent if sent else 0.0
    sent = result.get("rate_sent") or 0
    return 100.0 * max(0.0, sent - result.get("rate_received", 0)) / sent if sent else 0.0


def ab_main(args):
    progs = Programs(os.path.abspath(args.build))
    progs_b = Programs(os.path.abspath(args.build_b)) if args.build_b else None
    doc = ab_run(progs, args.program, args.a, args.b, args.rounds, args.seconds, args.metric, progs_b=progs_b)
    doc["fingerprint"] = fingerprint()
    doc["build_a"], doc["build_b"] = [os.path.relpath(b.build, ROOT) if b.build.startswith(ROOT) else b.build for b in (progs, progs_b or progs)]
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w") as f:
            json.dump(doc, f, indent=1, sort_keys=True)
            f.write("\n")
    thresholds = json.load(open(args.threshold_from))["threshold_percent"] if args.threshold_from else {}
    for k, v in doc["summary"].items():
        verdict = "  " + judge(v["delta_percent"], thresholds[k]) if k in thresholds else ""
        print("%s: a %.5g, b %.5g, delta %+.1f %%, pairs %.3f .. %.3f, spread %.1f %%%s" % (k, v["a_median"], v["b_median"], v["delta_percent"], v["ratio_least"],
                                                                                         v["ratio_largest"], v["pair_spread_percent"], verdict))
        if k in thresholds:
            doc.setdefault("judged", {})[k] = {"threshold_percent": thresholds[k], "verdict": judge(v["delta_percent"], thresholds[k])}
    if args.out and thresholds:
        with open(args.out, "w") as f:
            json.dump(doc, f, indent=1, sort_keys=True)
            f.write("\n")
    return 0


# ------------------------------------------------------------------------------------------------------------ the audit

def audit_main(args):
    """The rows of ladder_audit.toml: each delta against its base at every size, six rounds, the threshold from the base's own rounds against itself."""
    import tomllib
    with open(args.table, "rb") as f:
        table = tomllib.load(f)
    st = table["settings"]
    progs = Programs(os.path.abspath(args.build))
    out = args.out
    os.makedirs(out, exist_ok=True)
    only = set(args.only.split(",")) if args.only else None
    sizes = [int(x) for x in args.sizes.split(",")] if args.sizes else st["sizes"]

    def fill(text, size):
        return text.format(size=size, rest=size - 20, size8=size * 8, seconds="%gs" % st["seconds"], chunk=min(size, 8192), chunk_max=min(size, 64000))
    entries = [dict(d, kind="self") for d in table.get("self", [])] + [dict(d, kind="delta") for d in table.get("delta", [])]
    selfs = {d["name"]: d.get("a", "") for d in table.get("self", [])}
    for e in entries:
        if only and e["name"] not in only:
            continue
        for size in sizes:
            if e.get("sizes") and size not in e["sizes"]:
                continue  # a row taken at some sizes only (the datagram as large as the loopback takes: only where a message has more than one)
            path = os.path.join(out, "%s.%d.json" % (e["name"], size))
            if os.path.exists(path) and not args.force:
                continue
            base = fill(table["base"][e["program"]], size)
            own = e.get("a", selfs.get(e.get("base"), ""))  # a delta without an `a` of its own is taken against the `a` of its base
            a = base + " " + fill(own, size)
            b = a if e["kind"] == "self" else base + " " + fill(e["b"], size)
            print("audit: %s %d" % (e["name"], size), file=sys.stderr)
            doc = ab_run(progs, e["program"], a, b, st["rounds"], st["seconds"])
            doc.update({"name": e["name"], "size": size, "base": e.get("base"), "why": e.get("why", ""), "technique": e.get("technique", "")})
            with open(path, "w") as f:
                json.dump(doc, f, indent=1, sort_keys=True)
                f.write("\n")
    return 0


def judge(delta, threshold):
    if delta is None:
        return "no number"
    if delta >= threshold:
        return "better, beyond %.1f %%" % threshold
    if delta <= -threshold:
        return "worse, beyond %.1f %%" % threshold
    return "within %.1f %%" % threshold


def audit_compact(out, table_path):
    """One row per technique: the delta of the received rate at each size and its verdict (+ better beyond the threshold, - worse beyond, = within)."""
    import tomllib
    with open(table_path, "rb") as f:
        table = tomllib.load(f)
    docs = {}
    for fn in sorted(os.listdir(out)):
        if fn.endswith(".json"):
            d = json.load(open(os.path.join(out, fn)))
            docs[(d["name"], d["size"])] = d
    sizes = table["settings"]["sizes"]
    lines = ["| Row | Technique | Base | " + " | ".join("%d B" % z for z in sizes) + " | Thresholds | Verdict |", "| --- | --- | --- | " + " | ".join("---" for _ in sizes) + " | --- | --- |"]
    for e in table["self"] + table["delta"]:
        cells, thr, marks = [], [], []
        for z in sizes:
            d = docs.get((e["name"], z))
            if d is None:
                cells.append("not taken" if not e.get("sizes") or z in e["sizes"] else "-")
                continue
            rate = d["metrics"][0]
            sm = d["summary"][rate]
            ref = docs.get((e.get("base") or e["name"], z))
            t = (ref["threshold_percent"][rate] if ref else None) or sm["pair_spread_percent"] * SPREAD_FACTOR
            thr.append("%.1f" % t)
            if "base" in e:
                v = judge(sm["delta_percent"], t)
                marks.append("+" if v.startswith("better") else ("-" if v.startswith("worse") else "="))
                cells.append("%+.1f %% (%s)" % (sm["delta_percent"], marks[-1]))
            else:
                cells.append("spread %.1f %%" % sm["pair_spread_percent"])
        verdict = "self" if "base" not in e else ("worse beyond at some size" if "-" in marks else ("better beyond at some size, worse at none" if "+" in marks else "within at every size"))
        lines.append("| `%s` | %s | %s | %s | %s %% | %s |" % (e["name"], e.get("technique", "the base against itself"), "`%s`" % e["base"] if "base" in e else "", " | ".join(cells), " / ".join(thr), verdict))
    return "\n".join(lines)


def audit_report(out, table_path):
    """The markdown table of an audit directory: per delta and size the delta of the received rate, the threshold of its base, the verdict."""
    import tomllib
    with open(table_path, "rb") as f:
        table = tomllib.load(f)
    docs = {}
    for fn in sorted(os.listdir(out)):
        if fn.endswith(".json") and fn != "audit.json":
            d = json.load(open(os.path.join(out, fn)))
            docs[(d["name"], d["size"])] = d
    lines = ["| delta | program | base | size | rate A | rate B | delta | threshold | verdict | sender cores A / B | loss A / B |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    selfs = {(d["name"], d["size"]): d for d in docs.values() if d["self"]}
    for (name, size), d in sorted(docs.items(), key=lambda kv: (not kv[1]["self"], kv[0][0], kv[0][1])):
        rate = d["metrics"][0]
        cpu = d["metrics"][1] if len(d["metrics"]) > 1 else None
        sm = d["summary"][rate]
        ref = selfs.get((d.get("base") or name, size))
        thr = ref["threshold_percent"][rate] if ref else sm["pair_spread_percent"] * SPREAD_FACTOR
        verdict = "self: spread %.1f %%, threshold %.1f %%" % (sm["pair_spread_percent"], thr) if d["self"] else judge(sm["delta_percent"], thr)
        cores = "%.2f / %.2f" % (d["summary"][cpu]["a_median"], d["summary"][cpu]["b_median"]) if cpu else ""
        lines.append("| %s | %s | %s | %d | %.0f | %.0f | %+.1f %% | %.1f %% | %s | %s | %.2f / %.2f %% |" % (
            name, d["program"], d.get("base") or "", size, sm["a_median"], sm["b_median"], sm["delta_percent"], thr, verdict, cores,
            d["loss_percent_median"]["a"], d["loss_percent_median"]["b"]))
    return "\n".join(lines)


def show_main(args):
    doc = json.load(open(args.file))
    if "summary" in doc:
        for k, v in doc["summary"].items():
            print("%s: a %.5g, b %.5g, delta %+.1f %%, spread %.1f %%" % (k, v["a_median"], v["b_median"], v["delta_percent"], v["pair_spread_percent"]))
    else:
        print(json.dumps({k: (list(v.keys()) if isinstance(v, dict) else v) for k, v in doc.items()}, indent=1)[:2000])
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("--out", default=os.path.join(ROOT, "results", "ladder"))
    t.add_argument("--build", default=os.path.join(ROOT, "build", "bench-release"))
    t.add_argument("--rungs", default="0,m,1a,1b,1s,1i,2,k,p,f,e")
    t.add_argument("--seconds", type=float, default=2.0)
    t.add_argument("--merge", action="store_true", help="keep the rungs and cases of the files that this take does not redo")
    t.add_argument("--rounds", type=int, default=ladder_levels.ROUNDS, help="rounds of the levels")
    t.add_argument("--only", help="cases or groups of the levels, by name (ladder_levels.py)")
    t.add_argument("--examples-side", action="append", default=[], metavar="NAME=REV", help="rung e: a side of the take and the revision of the library whose examples it runs (default HEAD); repeat for more sides")
    t.add_argument("--examples-build", help="rung e: a build folder of the examples to use as it is (for trying the tool)")
    t.add_argument("--allow-dirty", action="store_true", help="for trying the tool: take from trees with changed files")
    a = sub.add_parser("ab")
    a.add_argument("program", choices=["raw_mmsg", "raw_tcp", "raw_sctp", "udp_mmsg", "tcp_framed", "sctp_msg"])
    a.add_argument("--a", required=True)
    a.add_argument("--b", required=True)
    a.add_argument("--rounds", type=int, default=6)
    a.add_argument("--seconds", type=float, default=2.0)
    a.add_argument("--metric", action="append")
    a.add_argument("--out")
    a.add_argument("--build", default=os.path.join(ROOT, "build", "bench-release"))
    a.add_argument("--threshold-from", help="the file of a self-against-self take (audit row): its thresholds judge the deltas")
    a.add_argument("--build-b", help="a build folder for the programs of side B (a change of the program itself against the build of side A)")
    u = sub.add_parser("audit")
    u.add_argument("--table", default=os.path.join(HERE, "ladder_audit.toml"))
    u.add_argument("--out", default=os.path.join(ROOT, "results", "ladder", "audit"))
    u.add_argument("--build", default=os.path.join(ROOT, "build", "bench-release"))
    u.add_argument("--only")
    u.add_argument("--sizes")
    u.add_argument("--force", action="store_true")
    r = sub.add_parser("audit-report")
    r.add_argument("--table", default=os.path.join(HERE, "ladder_audit.toml"))
    r.add_argument("--out", default=os.path.join(ROOT, "results", "ladder", "audit"))
    r.add_argument("--compact", action="store_true", help="one row per technique, the three sizes side by side")
    s = sub.add_parser("show")
    s.add_argument("file")
    args = ap.parse_args(argv)
    try:
        if args.cmd == "audit-report":
            print(audit_compact(args.out, args.table) if args.compact else audit_report(args.out, args.table))
            return 0
        return {"take": take_main, "ab": ab_main, "audit": audit_main, "show": show_main}[args.cmd](args)
    except PowerLost as e:
        print("ladder: " + str(e), file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
