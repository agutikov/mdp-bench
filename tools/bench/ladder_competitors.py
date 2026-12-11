#!/usr/bin/env python3
"""ladder_competitors.py: the library against the competitors, one take, every cell under the same conditions.

  ladder_competitors.py take [--rounds N] [--out FILE] [--only KEYS] [--before REV]

At each of 1 KiB, 4 KiB, 64 KiB and 1 MiB, one pair of processes over the loopback, one way:

  the library      mdp_calls through two pairs of calls, and mdp_peer consuming and writing the payload; both processes on CPUs 2,4,6,8
  the competitors  tcp_framed, udp_mmsg and sctp_msg, as they were (the build of REV, default the build `competitors-before` of
                   tools/builds.toml) and as they are in this tree, in two forms: the consume form (--no-verify: neither side writes or reads the payload, as the library's
                   consume-only rows) and the verified form (the peer's payload written and checked); the sender on CPU 2, the receiver on 4
  the raw ceiling raw_tcp and raw_mmsg (with segmentation and coalescing where a datagram fits), the programs of ladder.py

The competitors' CPU a message is read the way the library's rows are: the on-CPU time of every thread of both processes inside the
window (/proc/PID/task/*/schedstat), over the messages of the window. The whole list is taken `rounds` times, one round after the other,
with a rest between two runs; before each run the host state is read (a run on which mains power went offline is thrown away and taken
again) and the busy share of the ladder's CPUs is waited on. Writes results/ladder/competitors.json, which
tools/results/ladder_page.py turns into the section of the ladder page. Orientation only.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import builds  # noqa: E402
import ladder  # noqa: E402
import ladder_levels as levels  # noqa: E402

ROUNDS = 3
REST = 3.0
SIZES = (1024, 4096, 65536, 1048576)
# messages open at a time and the library's block, by size (the rows of ladder.md, "Messages of 4 KiB and more")
LIBRARY = {1024: (4096, "1KiB", None), 4096: (1024, "4KiB", 4096), 65536: (64, "8KiB", 8192), 1048576: (8, "8KiB", 8192)}
SEND_CPU, RECV_CPU = 2, 4


class Row:
    def __init__(self, key, size, group, label, kind, **how):
        self.key, self.size, self.group, self.label, self.kind, self.how = key, size, group, label, kind, how


def rows():
    out = []
    for size in SIZES:
        window, block, block_bytes = LIBRARY[size]
        many = block_bytes is not None and size > block_bytes
        base = ["--size", str(size), "--window", str(window)] + (["--block", str(block_bytes)] if block_bytes else [])
        out += [Row("mdp-calls-sendrecv-%d" % size, size, "mdp", "MDP, mdp_calls: send(), poll_events(), receive()", "calls", args=base),
                Row("mdp-calls-batch-%d" % size, size, "mdp", "MDP, mdp_calls: %s, completed(); take(), release()" % ("claim_message(), commit_message()" if many else "claim(), commit()"), "calls",
                    args=base + ["--send", "claim-message" if many else "claim", "--recv", "take"]),
                Row("mdp-peer-consume-%d" % size, size, "mdp", "MDP, mdp_peer consuming (neither side writes or reads the payload)", "peer", consume=True, window=window, block=block),
                Row("mdp-peer-writing-%d" % size, size, "mdp", "MDP, mdp_peer writing and checking the payload", "peer", consume=False, window=window, block=block)]
        chunk = min(size, 8192)
        tuned_udp = ["--batch", "248", "--gso", "62", "--gro", "true"]  # the kept techniques (ladder_audit_competitors.toml), flags and not defaults: the earlier takes keep their meaning
        # a datagram of 64 000 B: the receive buffer (4 MiB) holds 65 of them, so a call of more loses datagrams and no segmentation applies
        tuned_tcp = ["--batch", "512", "--batch-bytes", "1MiB", "--one-iov", "true"]
        for form, flags in (("consume", ["--no-verify"]), ("verified", [])):
            for build, tag in (("before", "as it was"), ("main", "tuned")):
                out.append(Row("tcp-%s-%s-%d" % (build, form, size), size, "tcp", "tcp_framed %s, %s" % (tag, form), "bench", program="tcp_framed", build=build, args=flags + (tuned_tcp if build == "main" else [])))
                udp_flags = ["--chunk", str(chunk)] + (tuned_udp if build == "main" else [])
                out.append(Row("udp-%s-%s-%d" % (build, form, size), size, "udp", "udp_mmsg %s, %s, datagrams of %s" % (tag, form, "%d B" % chunk), "bench", program="udp_mmsg", build=build, args=flags + udp_flags))
            if size > 8192:
                out.append(Row("udp-main-max-%s-%d" % (form, size), size, "udp", "udp_mmsg tuned, %s, datagrams of 64000 B" % form, "bench", program="udp_mmsg", build="main",
                               args=flags + ["--chunk", "64000", "--batch", "16"]))
            out.append(Row("sctp-%s-%d" % (form, size), size, "sctp", "sctp_msg, %s" % form, "bench", program="sctp_msg", build="main", args=flags))
        out.append(Row("raw-tcp-%d" % size, size, "raw", "raw_tcp: a stream, no framing, no payload (the ceiling of a stream)", "raw", program="raw_tcp", args=["--iov", str(size)]))
        if size <= 4096:
            d = size + 20
            n = min(62, 65507 // d)
            out.append(Row("raw-mmsg-%d" % size, size, "raw", "raw_mmsg: UDP_SEGMENT %d datagrams a message and UDP_GRO, no payload (the ceiling of UDP)" % n, "raw", program="raw_mmsg",
                           args=["--gso", str(d), "--iov", str(d * n), "--batch", "8", "--gro"]))
        elif size == 65536:
            out.append(Row("raw-mmsg-%d" % size, size, "raw", "raw_mmsg: one datagram of 65000 B a message of the kernel, no payload (the ceiling of UDP)", "raw", program="raw_mmsg", args=["--iov", "65000"]))
    return out


def build_before(rev, mdp_rev):
    folder = builds.make("cmp-before", mdp_rev, bench_rev=rev)
    builds.run(["ninja", "-C", folder, "tools/bench/tcp_framed", "tools/bench/udp_mmsg"])
    return folder


class Taker:
    def __init__(self, folders, seconds=levels.SECONDS, warmup=levels.WARMUP):
        self.folders, self.seconds, self.warmup = folders, seconds, warmup
        self.runner = levels.Runner(folders, ladder, seconds, warmup)

    def run(self, row):
        return getattr(self, "run_" + row.kind)(row)

    def run_calls(self, row):
        c = levels.Case(row.key, "cmp", row.label, "calls", args=row.how["args"], build="main")
        got = self.runner.run_calls(c)
        got["gbytes"] = got["rate"] * row.size / 1e9
        got["eligible"] = got["all_once"]
        return got

    def run_peer(self, row):
        c = levels.Case(row.key, "cmp", row.label, "peer", consume=row.how["consume"], pattern="uni", window=row.how["window"], config="", build="main",
                        cpus=levels.LIBRARY_CPUS, size=row.size, env={}, api="calls", block=row.how["block"])
        got = self.runner.run_peer(c)
        got["gbytes"] = got["rate"] * row.size / 1e9
        return got

    def run_raw(self, row):
        prog = row.how["program"]
        got = self.runner.sides_of(prog, row.how["args"], "recv_datagrams_per_s" if prog == "raw_mmsg" else "recv_messages_per_s")
        if prog == "raw_mmsg":
            got["rate"] *= 1  # datagrams: a message of the ladder is one datagram of the payload's size
        got["gbytes"] = got["rate"] * row.size / 1e9
        return got

    def run_bench(self, row):
        how = row.how
        exe = os.path.join(self.folders[how["build"]], "tools", "bench", how["program"])
        port = ladder.free_port()
        with tempfile.TemporaryDirectory(prefix="ladder_cmp_") as d:
            common = ["--quiet", "--profile", "iops", "--size", str(row.size)]

            def cmd(who, extra):
                return [exe] + common + ["--json", os.path.join(d, who + ".json"), "--verdicts", os.path.join(d, who + ".verdicts.json"), "--drain-timeout", "20s"] + row.how["args"] + extra

            rx_cmd = cmd("rx", ["--listen", "%s:%d" % (levels.LOCAL, port), "--expect-sources", "1", "--cpu", str(RECV_CPU)])
            tx_cmd = cmd("tx", ["--dest", "%s:%d" % (levels.LOCAL, port), "--cpu", str(SEND_CPU), "--duration", "%gs" % (self.seconds + self.warmup), "--warmup", "%gs" % self.warmup])
            rx = subprocess.Popen(rx_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            tx = None
            try:
                time.sleep(0.4)
                start = time.monotonic()
                tx = subprocess.Popen(tx_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
                readings = []
                for at in (self.warmup + 0.3, self.warmup + self.seconds - 0.2):
                    time.sleep(max(0.0, start + at - time.monotonic()))
                    readings.append((time.monotonic(), levels.task_times(tx.pid), levels.task_times(rx.pid)))
                _, tx_err = tx.communicate(timeout=120)
                try:
                    _, rx_err = rx.communicate(timeout=30)
                except subprocess.TimeoutExpired:
                    rx.send_signal(2)  # a stream that is not complete (datagrams lost): stopped, it writes what it has
                    _, rx_err = rx.communicate(timeout=60)
            finally:
                for p in (tx, rx):
                    if p is not None and p.poll() is None:
                        p.kill()
                        p.wait()
            docs = {}
            for who in ("tx", "rx"):
                docs[who] = json.load(open(os.path.join(d, who + ".json")))
                docs[who + "v"] = json.load(open(os.path.join(d, who + ".verdicts.json")))
        sent, got = docs["tx"], docs["rx"]
        rate = got["msgs_per_s"]
        (w0, tx0, rx0), (w1, tx1, rx1) = readings
        messages = rate * (w1 - w0)
        send_ns = sum(v - tx0.get(n, 0) for n, v in tx1.items()) / messages
        recv_ns = sum(v - rx0.get(n, 0) for n, v in rx1.items()) / messages
        lost = max(0, sent["tx_messages"] - got["rx_messages"])
        failed = sorted(set(docs["txv"]["failed"]) | set(docs["rxv"]["failed"]))
        return {"rate": rate, "gbytes": got["payload_gbytes_per_s"], "send_ns": send_ns, "recv_ns": recv_ns, "loss_percent": 100.0 * lost / max(1, sent["tx_messages"]),
                "exit": [tx.returncode, rx.returncode], "eligible": docs["txv"]["eligible"] and docs["rxv"]["eligible"], "failed": failed,
                "label": got.get("primary_label"), "verify": sent.get("verify"), "command": [os.path.basename(exe)] + row.how["args"] + ["--size", str(row.size)],
                "settings": got.get("library_config"), "cpus": "%d,%d" % (SEND_CPU, RECV_CPU)}


def take(args):
    folders = {"main": os.path.abspath(args.build)}
    revs = ladder.revisions(args.allow_dirty)
    ladder.shell(["ninja", "-C", folders["main"]], stdout=subprocess.DEVNULL)
    folders["before"] = build_before(args.before, args.before_mdp)
    chosen = [r for r in rows() if not args.only or any(r.key.startswith(k) or r.group == k for k in args.only.split(","))]
    taker = Taker(folders)
    doc = {"schema": 1, "fingerprint": ladder.fingerprint(), "rounds": args.rounds, "seconds": taker.seconds, "warmup": taker.warmup, "sizes": list(SIZES), "revisions": revs,
           "before": {"bench": ladder.git(ROOT, "rev-parse", args.before + "^{commit}")}, "library_cpus": levels.LIBRARY_CPUS,
           "baseline_cpus": "%d (sender), %d (receiver)" % (SEND_CPU, RECV_CPU),
           "cases": [{"key": r.key, "size": r.size, "group": r.group, "label": r.label, "kind": r.kind, "runs": [], "failed": []} for r in chosen]}
    out = args.out
    for n in range(1, args.rounds + 1):
        # the first row of a round moves one place a round, so that a drift of the host does not fall on one row alone
        shift = (n - 1) * 7 % len(chosen) if chosen else 0
        order = list(range(len(chosen)))[shift:] + list(range(len(chosen)))[:shift]
        for i in order:
            row, cell = chosen[i], doc["cases"][i]
            time.sleep(REST)
            quiet = ladder.wait_for_quiet()
            try:
                got = ladder.measured("%s round %d" % (row.key, n), lambda row=row: taker.run(row))
            except (RuntimeError, subprocess.TimeoutExpired, OSError, KeyError, ValueError) as e:
                cell["failed"].append({"round": n, "why": str(e).replace(ROOT + os.sep, "")[-500:]})
                print("ladder: %s round %d FAILED: %s" % (row.key, n, e), file=sys.stderr, flush=True)
                continue
            run = dict(got["result"], round=n, busy_before=quiet, load=got["before"].get("load"), reasons=got["reasons"], discarded=got["discarded"])
            cell["runs"].append(run)
            print("ladder: %s round %d: %.3f M/s" % (row.key, n, run["rate"] / 1e6), file=sys.stderr, flush=True)
        with open(out + ".partial", "w") as f:
            json.dump(doc, f, indent=1)
    doc["state_end"] = ladder.host_state()
    with open(out, "w") as f:
        json.dump(doc, f, indent=1)
        f.write("\n")
    if os.path.exists(out + ".partial"):
        os.remove(out + ".partial")
    print(out)
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    t = sub.add_parser("take")
    t.add_argument("--rounds", type=int, default=ROUNDS)
    t.add_argument("--out", default=os.path.join(ROOT, "results", "ladder", "competitors.json"))
    t.add_argument("--build", default=os.path.join(ROOT, "build", "bench-release"))
    t.add_argument("--only", help="keys or groups (mdp, tcp, udp, sctp, raw), comma separated")
    t.add_argument("--before", default=builds.rev("competitors-before", "bench"),
                   help="the revision of this repository the competitors 'as they were' are built from")
    t.add_argument("--before-mdp", default=builds.rev("competitors-before", "mdp"),
                   help="the revision of the library that build is configured with (the baselines link none of it; the bench revision still builds against it)")
    t.add_argument("--allow-dirty", action="store_true")
    args = p.parse_args()
    return {"take": take}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
