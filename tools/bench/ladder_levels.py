#!/usr/bin/env python3
"""ladder_levels.py: the levels of the ladder at 1 KiB (and the library's rows at 4 KiB), every cell under the same conditions.

Used by `ladder.py take` (rung k); the list of cases is here, written once. Conditions of every cell: a window of 3 s after a
warm-up of 1 s; the whole list is taken three times over, one round after the other, so that a slow drift of the host falls on
every case; one sender and one receiver on the CPUs below.

  raw programs     sender on CPU 2, receiver on CPU 4
  raw_mdp          protocol threads on 2 and 4; application threads on 6 and 8; the split threads on 10 and 12
  the library      both processes (mdp_peer) or the whole run (mdp_calls) on the four CPUs 2,4,6,8, as the quick set pins them

A cell gives the rate, the CPU time a message costs each side (raw programs: the busy time of the side's CPU, the loopback's
softirq included, the receiver's from a second run with a blocking receive; raw_mdp: the time its threads found work; the
library: the CPU time of all threads of the process, /proc/PID/task/*/schedstat, inside the window) and what the program says of
its own delivery. Nothing here judges a number.
"""
import json
import os
import socket
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

ROUNDS = 3
SECONDS = 3.0
WARMUP = 1.0
LIBRARY_CPUS = "2,4,6,8"
LIBRARY_CPUS_7 = "2,4,6,8,10,12,14"
RAW_MDP_CPUS = "2,4,6,8,10,12"
WINDOW = 4096                      # messages (or requests) open at a time, where a case does not say otherwise
DATAGRAM = 1044                    # the library's datagram of a 1 KiB message: a header of 20 bytes and the block
KEYS = "send_wait=gather_after_round;peer_traffic_counters=false;receive_clock=call"
HISTOGRAMS = "latency_histograms=true;recovery_histograms=true"
LOCAL = "127.0.0.1"


class Case:
    def __init__(self, key, group, label, kind, **how):
        self.key, self.group, self.label, self.kind, self.how = key, group, label, kind, how


# ------------------------------------------------------------------------------------------------------------------ the list

def raw_cases():
    out = [Case("mem", "raw", "memory: one thread copies 1 KiB blocks through 256 MiB", "mem", pool="256MiB"),
           Case("mem-cache", "raw", "cache: one thread copies 1 KiB blocks within 128 KiB", "mem", pool="128KiB"),
           Case("udp", "raw", "raw_mmsg: UDP, datagrams of 1044 B, one message of the kernel each", "mmsg", args=["--iov", str(DATAGRAM)])]
    for gro in (False, True):
        for n in (8, 16, 32, 62):
            key = "udp-gso%d%s" % (n, "-gro" if gro else "")
            what = "raw_mmsg: UDP_SEGMENT, %d datagrams a message%s" % (n, ", with UDP_GRO" if gro else "")
            args = ["--gso", str(DATAGRAM), "--iov", str(DATAGRAM * n), "--batch", "8"] + (["--gro"] if gro else [])
            out.append(Case(key, "raw", what, "mmsg", args=args))
    out += [Case("tcp", "raw", "raw_tcp: a stream, 512 messages a writev, no framing", "stream", program="raw_tcp", args=[]),
            Case("sctp", "raw", "raw_sctp: an SCTP association", "stream", program="raw_sctp", args=[]),
            Case("udp_mmsg", "raw", "udp_mmsg: batch 32, the payload written and checked", "pair", program="udp_mmsg", batch="32"),
            Case("udp_raw", "raw", "udp_mmsg --batch 1 (the suite's udp_raw)", "pair", program="udp_mmsg", batch="1"),
            Case("tcp_framed", "raw", "tcp_framed: a message a write, framed and checked", "pair", program="tcp_framed", batch=None)]
    return out


def raw_mdp_cases():
    def c(key, group, label, args=""):
        return Case("s-" + key, group, label, "raw_mdp", args=args.split())

    old = "--form threads --fill full --lock --tx-copy --rx-copy --events-batch"
    return [
        c("codec", "stripped", "codec only: header written and read, nothing kept, confirmed or sent again", "--protocol off"),
        c("reliable", "stripped", "with the library's windows, confirmations and watermark; one thread a side"),
        c("clock", "added", "a clock read for every datagram", "--clock datagram"),
        c("stats", "added", "the statistics counted for every datagram", "--stats datagram"),
        c("lock", "added", "an uncontended mutex for every message", "--lock"),
        c("events", "added", "a queued event for every delivered message", "--events"),
        c("heap", "added", "an allocation for every message on both sides", "--heap"),
        c("tx-copy", "added", "send() copies the application's bytes", "--tx-copy"),
        c("fill", "added", "all 1 KiB written by the sender and read by the receiver", "--fill full"),
        c("checksum", "added", "CRC-32C of every datagram", "--checksum"),
        c("rx-view", "added", "the message read in the receive slot (one copy less)", "--rx-view"),
        c("sleep", "added", "a thread with nothing to do sleeps on its socket", "--idle sleep"),
        c("together", "added", "clock, statistics, mutex, event and allocation together", "--clock datagram --stats datagram --lock --events --heap"),
        c("threads", "forms", "an application thread and a protocol thread a side", "--form threads"),
        c("threads-fill", "forms", "two threads, all bytes written and read", "--form threads --fill full"),
        c("threads-fill-copy", "forms", "two threads, all bytes, send() copies", "--form threads --fill full --tx-copy"),
        c("threads-sleep", "forms", "two threads, sleeping when idle", "--form threads --idle sleep"),
        c("threads-checksum", "forms", "two threads with the checksum", "--form threads --checksum"),
        c("split-tx", "forms", "a third thread on the sender that only calls sendmmsg", "--form threads --split-tx"),
        c("split-rx", "forms", "a third thread on the receiver that only calls recvmmsg", "--form threads --split-rx"),
        c("split-both", "forms", "both of them", "--form threads --split-tx --split-rx"),
        c("old-calls", "forms", "two threads and the costs of today's calls: bytes written and read, a mutex, a copy on send, an owned buffer on receive, events by batch", old),
        c("old-calls-datagram", "forms", "the same with the clock and the statistics for every datagram", old + " --clock datagram --stats datagram"),
        c("segments8", "batch", "8 datagrams a message of the kernel", "--segments 8"),
        c("segments16", "batch", "16", "--segments 16"),
        c("segments32", "batch", "32", "--segments 32"),
        c("calls1", "batch", "one message a sendmmsg (62 datagrams)", "--calls 1"),
        c("flight1024", "batch", "1024 datagrams in flight (the base has 2048)", "--flight 1024"),
        c("flight4096", "batch", "4096 datagrams in flight", "--flight 4096"),
        c("span65536", "batch", "65536 send slots (the base has 8192)", "--span 65536"),
        c("loss100k-timer", "loss", "1 datagram in 100 000 lost, sent again by the timer only", "--drop 100000"),
        c("loss100k-early", "loss", "1 in 100 000, sent again as soon as 64 later ids are confirmed", "--drop 100000 --early 64"),
        c("loss1k-timer", "loss", "1 in 1000, timer only", "--drop 1000"),
        c("loss1k-early", "loss", "1 in 1000, early", "--drop 1000 --early 64"),
        c("loss100-early", "loss", "1 in 100, early", "--drop 100 --early 64"),
        c("slow-drop", "slow", "two threads, the consumer takes 300 ns a message, a full ring drops unconfirmed", "--form threads --consume-ns 300 --slow drop"),
        c("slow-hold", "slow", "the same, confirmations held back while the ring is over half full", "--form threads --consume-ns 300 --slow hold"),
    ]


# The slow consumer of mdp_calls. The window is above the library's default of messages open to a peer (max_enqueued_messages), so the key is set to it.
SLOW = ["--consume-ns", "1000", "--window", "16384", "--config", "max_rx_queue=8192;max_enqueued_messages=16384"]


BATCH = ["--send", "claim", "--recv", "take"]


# Messages of 4 KiB and more through every call of the data path (S28): (size, block_size, messages open at a time), and the rows of
# the page: (key, what the application calls, the arguments, from which size on: a message of one datagram or of several blocks).
LARGE = ((4096, 4096, 1024), (8192, 8192, 512), (65536, 8192, 64), (65536, 4096, 64), (1048576, 4096, 8), (1048576, 8192, 8))
LARGE_CALLS = (
    ("a", "send(), poll_events(), receive()", [], "any", (1, 1, 1, 0)),
    ("b", "send(), poll_events(), take(), release()", ["--recv", "take"], "any", (1, 1, 0, 0)),
    ("c", "claim(), commit(), completed(), receive()", ["--send", "claim"], "one", (0, 1, 1, 0)),
    ("d", "claim(), commit(), completed(), take(), release()", ["--send", "claim", "--recv", "take"], "one", (0, 1, 0, 0)),
    ("e", "claim_message(), commit_message(), completed(), receive()", ["--send", "claim-message"], "many", (0, 1, 1, 0)),
    ("f", "claim_message(), commit_message(), completed(), take(), release()", ["--send", "claim-message", "--recv", "take"], "many", (0, 1, 0, 0)),
    ("g", "row f, then linearize() into the application's buffer", ["--send", "claim-message", "--recv", "take-linearize"], "many", (0, 1, 0, 1)),
)


def calls_cases():
    def c(key, label, args=(), build="main", group="api"):
        return Case("c-" + key, group, label, "calls", args=list(args), build=build)

    large = [Case("c-large-%d-%d-%s" % (size, block, key), "large", what, "calls", args=["--size", str(size), "--block", str(block), "--window", str(window)] + list(args),
                  build="main", copies=copies)
             for size, block, window in LARGE for key, what, args, where, copies in LARGE_CALLS if where in ("any", "one" if size <= block else "many")]
    return large + [
        c("base", "send(), outcomes by poll_events() waiting, receive() of up to 256 waiting"),
        c("send-batch", "send_batch() of 62", ["--send", "batch"]),
        c("send-list", "send() to a list of one peer", ["--send", "list"]),
        c("events-poll", "outcomes by poll_events() polling", ["--done", "events-poll"]),
        c("state", "outcomes by message_state() of the oldest", ["--done", "state"]),
        c("states", "outcomes by message_states() of the 62 oldest", ["--done", "states"]),
        c("recv-poll", "receive() polling", ["--recv", "poll"]),
        c("recv-one", "receive() of one message a call", ["--recv", "one"]),
        c("filter", "with a packet filter that lets everything through (config::filter)", ["--filter"]),
        c("trace", "with the message trace (message_trace_capacity=65536)", ["--config", "message_trace_capacity=65536"]),
        c("checksum", "with checksum=crc32c", ["--config", "checksum=crc32c"]),
        c("snapshot", "with stats_snapshot() every millisecond on both sides", ["--snapshot-ms", "1"]),
        c("keys-tcmalloc", "the base with the settings that go further and tcmalloc", ["--config", KEYS], build="tcmalloc"),
        c("loss100", "one data datagram in 100 dropped by the receiver", ["--drop", "100"], group="repair"),
        c("loss100-timer", "the same, early_retransmission_distance=0", ["--drop", "100", "--config", "early_retransmission_distance=0"], group="repair"),
        c("loss10000", "one in 10000 dropped", ["--drop", "10000"], group="repair"),
        c("loss10000-timer", "the same, early_retransmission_distance=0", ["--drop", "10000", "--config", "early_retransmission_distance=0"], group="repair"),
        c("slow", "an application that takes 1 us a message, 16384 open, max_rx_queue=8192", SLOW, group="repair"),
        c("slow-drop", "the same, confirmation_hold_percent=0", SLOW[:-1] + [SLOW[-1] + ";confirmation_hold_percent=0"], group="repair"),
        c("claim", "claim() and commit() of 62, outcomes by completed(), receive() as the first row", ["--send", "claim"]),
        c("take", "send() as the first row, receiving by take() and release()", ["--recv", "take"]),
        c("claim-take", "claim(), commit(), completed(); take(), release()", BATCH),
        c("claim-take-checksum", "the same with checksum=crc32c", BATCH + ["--config", "checksum=crc32c"]),
        c("claim-take-round248", "the batch calls with max_data_datagrams_per_peer=248 (the default is 62)", BATCH + ["--config", "max_data_datagrams_per_peer=248"]),
        c("claim-take-loss100", "the batch calls, one data datagram in 100 dropped", BATCH + ["--drop", "100"], group="repair"),
        c("claim-take-slow", "the batch calls, the slow application above", BATCH + SLOW, group="repair"),
    ]


def peer_cases():
    def c(key, group, label, consume=True, pattern="uni", window=WINDOW, config="", build="main", cpus=LIBRARY_CPUS, size=1024, env=None, api="calls", block=None):
        return Case("p-" + key, group, label, "peer", consume=consume, pattern=pattern, window=window, config=config, build=build, cpus=cpus, size=size,
                    env=env or {}, api=api, block=block)

    out = [
        c("consume", "library", "one way, the peers neither write nor read the payload"),
        c("consume-histograms", "library", "the same with both histograms on (as the quick set and the sweeps run)", config=HISTOGRAMS),
        c("writing", "library", "one way, the peers write and check the payload", consume=False),
        c("rr-consume", "library", "request/response, 4096 requests open, consuming (requests/s)", pattern="reqresp"),
        c("rr-writing", "library", "request/response, writing and checking (requests/s)", pattern="reqresp", consume=False),
        c("window256", "window", "256 messages open", window=256),
        c("window1024", "window", "1024 open", window=1024),
        c("window16384", "window", "16384 open (max_enqueued_messages=16384: the default is 8192)", window=16384, config="max_enqueued_messages=16384"),
        c("writing-1024", "window", "writing, 1024 open", window=1024, consume=False),
        c("cpus7", "window", "both processes on seven CPUs instead of four", cpus=LIBRARY_CPUS_7),
        c("keys", "further", KEYS, config=KEYS),
        c("tcmalloc", "further", "tcmalloc", build="tcmalloc"),
        c("jemalloc", "further", "jemalloc", build="jemalloc"),
        c("mimalloc", "further", "mimalloc", build="mimalloc"),
        c("keys-tcmalloc", "further", "the keys above and tcmalloc", config=KEYS, build="tcmalloc"),
        c("keys-tcmalloc-writing", "further", "the same, writing", config=KEYS, build="tcmalloc", consume=False),
        c("keys-tcmalloc-rr", "further", "the same, request/response consuming (requests/s)", config=KEYS, build="tcmalloc", pattern="reqresp"),
        c("no-segmentation", "offloads", "send_segmentation=false", config="send_segmentation=false"),
        c("no-coalescing", "offloads", "receive_coalescing=false", config="receive_coalescing=false"),
        c("no-offloads", "offloads", "both off", config="send_segmentation=false;receive_coalescing=false"),
        c("window-map", "keys", "meson option sender_window=map (the default is ring)", build="map"),
        c("clock-datagram", "keys", "receive_clock=datagram (the default is call)", config="receive_clock=datagram"),
        c("no-peer-counters", "keys", "peer_traffic_counters=false", config="peer_traffic_counters=false"),
        c("wait-no-gather", "keys", "send_wait=no_gather", config="send_wait=no_gather"),
        c("wait-short", "keys", "send_wait=gather_after_short_wait, send_wait_interval=50us", config="send_wait=gather_after_short_wait;send_wait_interval=50us"),
        c("wait-round", "keys", "send_wait=gather_after_round", config="send_wait=gather_after_round"),
        c("wait-sleep", "keys", "send_wait=fixed_sleep, send_wait_pause=20us", config="send_wait=fixed_sleep;send_wait_pause=20us"),
        c("pause50us", "keys", "send_wait_pause=50us", config="send_wait_pause=50us"),
        c("pause500us", "keys", "send_wait_pause=500us", config="send_wait_pause=500us"),
        c("pause2ms", "keys", "send_wait_pause=2ms", config="send_wait_pause=2ms"),
        c("rx-gather50us", "keys", "receive_gather_pause=50us", config="receive_gather_pause=50us"),
        c("rx-gather200us", "keys", "receive_gather_pause=200us", config="receive_gather_pause=200us"),
        c("rx-gather1ms", "keys", "receive_gather_pause=1000us", config="receive_gather_pause=1000us"),
        c("repeat300ms", "keys", "confirmation_repeat_delay=300ms", config="confirmation_repeat_delay=300ms"),
        c("span262144", "keys", "max_enqueued_packets=262144", config="max_enqueued_packets=262144"),
        c("span524288", "keys", "max_enqueued_packets=524288", config="max_enqueued_packets=524288"),
        c("round32", "keys", "max_data_datagrams_per_peer=32 (the default is 62)", config="max_data_datagrams_per_peer=32"),
        c("round248", "keys", "max_data_datagrams_per_peer=248", config="max_data_datagrams_per_peer=248"),
        c("batch-consume", "batch-api", "mdp_peer --api batch, consuming", api="batch"),
        c("batch-writing", "batch-api", "writing and checking the payload", api="batch", consume=False),
        c("batch-histograms", "batch-api", "consuming, both histograms on", api="batch", config=HISTOGRAMS),
        c("batch-checksum", "batch-api", "consuming, checksum=crc32c", api="batch", config="checksum=crc32c"),
        c("batch-round248", "batch-api", "consuming, max_data_datagrams_per_peer=248", api="batch", config="max_data_datagrams_per_peer=248"),
        c("checksum", "keys", "checksum=crc32c", config="checksum=crc32c"),
        c("flight0", "keys", "max_datagrams_in_flight=0 (no limit; the default is 2048)", config="max_datagrams_in_flight=0"),
        c("flight512", "keys", "max_datagrams_in_flight=512", config="max_datagrams_in_flight=512"),
        c("flight1024", "keys", "max_datagrams_in_flight=1024", config="max_datagrams_in_flight=1024"),
        c("flight8192", "keys", "max_datagrams_in_flight=8192", config="max_datagrams_in_flight=8192"),
        c("announce0", "keys", "watermark_announce_ids=0 (the watermark on the timer only)", config="watermark_announce_ids=0"),
        c("early0", "keys", "early_retransmission_distance=0", config="early_retransmission_distance=0"),
        c("hold0", "keys", "confirmation_hold_percent=0", config="confirmation_hold_percent=0"),
        c("reports0", "keys", "blocks_per_progress_report=0", config="blocks_per_progress_report=0"),
        c("probe-none", "probe", "the probe build as it is", build="probe"),
        c("probe-no-counters", "probe", "its per-datagram counters dropped", build="probe", env={"MDP_PROBE": "no_counters=1"}),
    ]
    for key, label, consume, pattern in (("consume-4k", "one way, consuming", True, "uni"), ("writing-4k", "one way, writing and checking", False, "uni"),
                                         ("rr-consume-4k", "request/response, 4096 requests open, consuming (requests/s)", True, "reqresp"),
                                         ("rr-writing-4k", "request/response, writing and checking (requests/s)", False, "reqresp")):
        out.append(c(key, "library4k", label, consume=consume, pattern=pattern, size=4096))
    return out


def cases():
    return raw_cases() + raw_mdp_cases() + calls_cases() + peer_cases()


# ------------------------------------------------------------------------------------------------------------------ one run

def relative(argv):
    """The command as it is recorded: paths of this tree without the place the tree is at."""
    return [a.replace(ROOT + os.sep, "") for a in argv]


def document(argv, timeout=180, env=None):
    """Runs a program that writes one JSON document to the standard output; (document, exit status)."""
    p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, env=env)
    try:
        return json.loads(p.stdout), p.returncode
    except ValueError:
        raise RuntimeError("%s exited %d: %s" % (" ".join(relative(argv)), p.returncode, p.stderr.strip()[-400:]))


def udp_port():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind((LOCAL, 0))
    port = s.getsockname()[1]
    s.close()
    return port


def task_times(pid):
    """{thread name: ns on a CPU} of the process `pid`."""
    out = {}
    base = "/proc/%d/task" % pid
    try:
        for task in os.listdir(base):
            with open("%s/%s/comm" % (base, task)) as f:
                name = f.read().strip()
            with open("%s/%s/schedstat" % (base, task)) as f:
                out[name] = out.get(name, 0) + int(f.read().split()[0])
    except (FileNotFoundError, ProcessLookupError):
        pass
    return out


class Runner:
    """Runs a case once. `builds` is {name: build folder of this tree}; `ladder` the module of ladder.py."""

    def __init__(self, builds, ladder, seconds=SECONDS, warmup=WARMUP):
        self.builds, self.ladder, self.seconds, self.warmup = builds, ladder, seconds, warmup

    def program(self, name, build="main"):
        for sub in ("tools/bench", "tools/raw_mdp", "tools/mdp_calls", "src/peer"):
            path = os.path.join(self.builds[build], sub, name)
            if os.path.exists(path):
                return path
        raise RuntimeError("%s is not in the build %s" % (name, build))

    def run(self, case):
        return getattr(self, "run_" + case.kind)(case)

    def window(self):
        return ["--duration", "%gs" % self.seconds, "--warmup", "%gs" % self.warmup]

    def run_mem(self, case):
        progs = self.ladder.Programs(self.builds["main"])
        r = self.ladder.mem_run(progs, "copy", 1024, 1, case.how["pool"], self.seconds)
        return {"rate": r["blocks_per_s"], "send_ns": 1e9 / r["blocks_per_s"], "recv_ns": None, "command": ["raw_mem", "copy", "--size", "1024", "--pool", case.how["pool"]]}

    def sides_of(self, program, case_args, field):
        """A raw program run twice: spinning for the rate and the sender's CPU, with a blocking receive for the receiver's."""
        ladder = self.ladder
        results, commands = [], []
        for extra in ([], ["--recv-wait", "wait"]):
            if program == "raw_mmsg":
                argv = ["--send-cpus", "2", "--recv-cpus", "4", "--rcvbuf", "8M", "--linger", "100ms"]
            else:
                argv = ["--send-cpus", "2", "--recv-cpus", "4"]
            if "--iov" not in case_args:
                argv = ["--iov", "1024"] + argv
            argv = case_args + argv + self.window() + extra
            exe = self.program(program)
            results.append(ladder.run_raw(exe, argv))
            commands.append([program] + argv)
        spin, wait = results
        rate = spin["rates"][field]
        lost = spin.get("lost_in_window", 0)
        sent = spin.get("window", {}).get("send_datagrams")
        return {"rate": rate, "send_ns": spin["cpu_busy"]["send"]["busy_cores"] / rate * 1e9,
                "recv_ns": wait["cpu_busy"]["recv"]["busy_cores"] / wait["rates"][field] * 1e9, "recv_wait_rate": wait["rates"][field],
                "loss_percent": 100.0 * lost / sent if sent else 0.0, "command": commands[0]}

    def run_mmsg(self, case):
        return self.sides_of("raw_mmsg", case.how["args"], "recv_datagrams_per_s")

    def run_stream(self, case):
        return self.sides_of(case.how["program"], case.how["args"], "recv_messages_per_s")

    def run_pair(self, case):
        progs = self.ladder.Programs(self.builds["main"])
        flags = ["--batch", case.how["batch"], "--chunk", "1024"] if case.how["batch"] else []
        r = self.ladder.pair_run(progs, case.how["program"], flags, [], 1024, self.seconds, extra_rx=flags)
        return {"rate": r["rate_received"], "send_ns": r["send_busy_cores"] / r["rate_sent"] * 1e9, "recv_ns": r["recv_busy_cores"] / r["rate_received"] * 1e9,
                "loss_percent": 100.0 * r["lost"] / max(1.0, r["rate_sent"] * (self.seconds + self.warmup)), "command": r["command"]}

    def run_raw_mdp(self, case):
        argv = [self.program("raw_mdp")] + case.how["args"] + self.window() + ["--cpus", RAW_MDP_CPUS]
        doc, status = document(argv)
        threads = doc["threads"]
        return {"rate": doc["rates"]["messages_per_s"], "send_ns": sum(t["ns"] for n, t in threads.items() if n.startswith("tx-")),
                "recv_ns": sum(t["ns"] for n, t in threads.items() if n.startswith("rx-")), "threads": threads, "per": doc["rates"],
                "loss": doc["loss"], "delivered": doc["accounting"]["delivered"], "checked": doc["accounting"]["checked"], "all_once": doc["accounting"]["all_once"], "exit": status,
                "command": ["raw_mdp"] + argv[1:]}

    def run_calls(self, case):
        argv = ["taskset", "-c", LIBRARY_CPUS, self.program("mdp_calls", case.how["build"])] + case.how["args"] + self.window()
        doc, status = document(argv)
        expected = case.how.get("copies")
        if expected:  # a row whose copies are not the ones of its calls fails the take
            got = doc["copies_bytes_per_message"]
            size = doc["config"]["message_bytes"]
            if any(abs(got[k] / size - e) > 0.01 for k, e in zip(("in", "placed", "out", "linearized"), expected)):
                raise RuntimeError("%s: copies a message %s, expected %s times the size" % (case.key, got, expected))
        sides = {side: doc[side]["cpu_ns_per_message"] for side in ("sender", "receiver")}
        return {"rate": doc["rates"]["messages_per_s"], "send_ns": sum(sides["sender"].values()), "recv_ns": sum(sides["receiver"].values()),
                "threads": {"%s/%s" % (side, n): v for side, t in sides.items() for n, v in t.items()},
                "calls": {side: doc[side]["calls_per_message"] for side in sides}, "functions": doc["functions"],
                "copies": doc["copies_bytes_per_message"], "size": doc["config"]["message_bytes"],
                "repair": doc["repair"], "delivered": doc["accounting"]["delivered"],
                "all_once": doc["accounting"]["all_once"], "exit": status, "command": ["mdp_calls"] + case.how["args"], "build": case.how["build"]}

    def run_peer(self, case):
        how = case.how
        exe = self.program("mdp_peer", how["build"])
        env = {k: v for k, v in os.environ.items() if k != "MDP_PROBE"}
        env.update(how["env"])
        block = how.get("block") or ("1KiB" if how["size"] == 1024 else "4KiB")
        common = ["taskset", "-c", how["cpus"], exe, "--log-level", "error", "--quiet", "--block-size", block, "--pattern", how["pattern"]]
        if how["config"]:
            common += ["--config", how["config"]]
        if how["consume"]:
            common.append("--consume-only")
        if how["api"] != "calls":
            common += ["--api", how["api"]]
        rx_port, tx_port = udp_port(), udp_port()
        with tempfile.TemporaryDirectory(prefix="ladder_peer_") as d:
            rx_cmd = common + ["--listen", "%s:%d" % (LOCAL, rx_port), "--expect-sources", "1", "--json", os.path.join(d, "rx.json")]
            tx_cmd = common + ["--listen", "%s:%d" % (LOCAL, tx_port), "--dest", "%s:%d" % (LOCAL, rx_port), "--size", str(how["size"]),
                               "--duration", "%gs" % (self.seconds + self.warmup), "--warmup", "%gs" % self.warmup, "--seed", "1",
                               "--outstanding", str(how["window"]), "--json", os.path.join(d, "tx.json")]
            rx = subprocess.Popen(rx_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env, text=True)
            tx = None
            try:
                time.sleep(0.4)
                start = time.monotonic()
                tx = subprocess.Popen(tx_cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, env=env, text=True)
                readings = []
                for at in (self.warmup + 0.3, self.warmup + self.seconds - 0.2):
                    time.sleep(max(0.0, start + at - time.monotonic()))
                    readings.append((time.monotonic(), task_times(tx.pid), task_times(rx.pid)))
                _, tx_err = tx.communicate(timeout=90)
                _, rx_err = rx.communicate(timeout=90)
            finally:
                for p in (tx, rx):
                    if p is not None and p.poll() is None:
                        p.kill()
                        p.wait()
            if tx.returncode != 0 or rx.returncode != 0:
                raise RuntimeError("mdp_peer exited %d and %d: %s" % (tx.returncode, rx.returncode, (tx_err + rx_err).strip()[-500:]))
            with open(os.path.join(d, "tx.json")) as f:
                sent = json.load(f)
            with open(os.path.join(d, "rx.json")) as f:
                got = json.load(f)
        rate = (sent if how["pattern"] == "reqresp" else got)["msgs_per_s"]
        (w0, tx0, rx0), (w1, tx1, rx1) = readings
        messages = rate * (w1 - w0)
        threads = {}
        totals = {}
        for side, a, b in (("sender", tx0, tx1), ("receiver", rx0, rx1)):
            for name, v in b.items():
                threads["%s/%s" % (side, name)] = (v - a.get(name, 0)) / messages
            totals[side] = sum(v - a.get(n, 0) for n, v in b.items()) / messages
        return {"rate": rate, "send_ns": totals["sender"], "recv_ns": totals["receiver"], "threads": threads,
                "resent_share": sent.get("retransmitted_bytes_share", 0.0), "command": ["mdp_peer"] + tx_cmd[4:-2], "build": how["build"],
                "cpus": how["cpus"], "env": how["env"], "size": how["size"], "window": how["window"], "pattern": how["pattern"]}


def idle_calls(runner, rounds=ROUNDS):
    """mdp_calls --idle, `rounds` times: the rows with the median of their times."""
    docs = []
    for _ in range(rounds):
        doc, status = document(["taskset", "-c", LIBRARY_CPUS, runner.program("mdp_calls"), "--idle"], timeout=600)
        if status != 0:
            raise RuntimeError("mdp_calls --idle exited %d" % status)
        docs.append([doc["calls"][k] for k in sorted(doc["calls"], key=int)])
    out = []
    for rows in zip(*docs):
        values = sorted(r["ns"] for r in rows)
        out.append({"function": rows[0]["function"], "note": rows[0]["note"], "calls": rows[0]["calls"], "ns": values[len(values) // 2], "runs": values})
    return out


def take(builds, ladder, rounds=ROUNDS, only=None, seconds=SECONDS, warmup=WARMUP, checkpoint=None, log=sys.stderr):
    """The document of the levels: every case `rounds` times, the rounds interleaved."""
    runner = Runner(builds, ladder, seconds, warmup)
    chosen = [c for c in cases() if only is None or c.key in only or c.group in only]
    out = {"schema": 1, "rounds": rounds, "seconds": seconds, "warmup": warmup, "window": WINDOW,
           "cases": [{"key": c.key, "group": c.group, "label": c.label, "kind": c.kind, "runs": [], "failed": []} for c in chosen]}
    for n in range(1, rounds + 1):
        for case, row in zip(chosen, out["cases"]):
            quiet = ladder.wait_for_quiet()
            try:
                got = ladder.measured("%s round %d" % (case.key, n), lambda case=case: runner.run(case), log=log)
            except (RuntimeError, subprocess.TimeoutExpired, OSError, KeyError, ValueError) as e:
                row["failed"].append({"round": n, "why": str(e).replace(ROOT + os.sep, "")[-500:]})
                print("ladder: %s round %d FAILED: %s" % (case.key, n, e), file=log)
                continue
            run = dict(got["result"], round=n, busy_before=quiet, load=got["before"].get("load"), reasons=got["reasons"], discarded=got["discarded"])
            row["runs"].append(run)
            print("ladder: %s round %d: %.3f M/s" % (case.key, n, run["rate"] / 1e6), file=log)
            log.flush()
        if checkpoint:
            checkpoint(out)
    if only is None or "idle" in only:
        out["idle"] = idle_calls(runner, rounds)
    return out
