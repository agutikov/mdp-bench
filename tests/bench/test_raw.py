#!/usr/bin/env python3
"""test_raw.py RAW_MEM RAW_MMSG RAW_TCP RAW_SCTP

Self-tests of the raw programs of tools/bench (docs/raw-programs.md). Counters only: no verdict reads a rate or a time.

  * raw_mem: the blocks and bytes of a counted run (per thread and in total), the copy and the fill in place (--verify) in each
    order, with non-temporal stores, by `rep movsb` and by vector moves, with blocks fetched ahead and with huge pages, the sum of the read mode against the sum computed here from the pool's known pattern, the
    refusal of bad options;
  * raw_mmsg: the worked examples of the page (calls = ceil(count / batch), datagrams = count, bytes = datagrams x payload, the
    receiver's count plus the loss equals what was sent), one to three iovecs, threads and sockets (one port each, one shared
    port with SO_REUSEPORT, several senders on one socket), connected or not, the pool of calls, spin and wait receive, a
    sender against a receiver that never reads (the loss is reported, the sender's count is exact), the two roles in two
    processes, UDP_SEGMENT and UDP_GRO (skipped by name when the kernel has none), the refusal of bad options;
  * raw_tcp: the bytes of a counted run, exactly the same at both ends (a stream loses nothing), calls and reads at their
    bounds, connections shared by threads, both calls, the refusal of bad options;
  * raw_sctp: the messages of a counted run (calls = ceil(count / batch), messages = count, the same count at the receiver, every
    message whole), one to three iovecs, streams, associations shared by threads, spin and wait receive, the refusal of bad options
    (all skipped by name when the host has no SCTP).
"""
import json
import math
import os
import socket
import subprocess
import sys
import tempfile
import time

MEM, MMSG, TCP, SCTP = sys.argv[1:5]
failures = []
skipped = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("  FAILED: " + what)


def run(exe, *args, expect=0, timeout=120):
    p = subprocess.run([exe] + [str(a) for a in args], capture_output=True, text=True, timeout=timeout)
    if p.returncode != expect:
        check(False, "%s %s exited %d, expected %d: %s" % (os.path.basename(exe), " ".join(map(str, args)), p.returncode, expect, p.stderr.strip()[:200]))
        return None
    return json.loads(p.stdout) if expect == 0 else None


def refused(exe, *args):
    p = subprocess.run([exe] + [str(a) for a in args], capture_output=True, text=True, timeout=60)
    check(p.returncode == 2 and p.stdout == "", "%s %s is refused with status 2 (got %d)" % (os.path.basename(exe), " ".join(map(str, args)), p.returncode))


# ---------------------------------------------------------------------------------------------------------------- raw_mem

def pattern_word_sum(pool, passes_blocks, size):
    """The sum of the 64-bit words of the first `passes_blocks` blocks of the walk over the pool (mod 2^64), from the pattern
    raw_mem writes: byte i is ((i * 2654435761) >> 24) & 255."""
    total = 0
    nblocks = pool // size
    for b in range(passes_blocks):
        off = (b % nblocks) * size
        for w in range(size // 8):
            word = 0
            for k in range(8):
                i = off + w * 8 + k
                word |= (((i * 2654435761) >> 24) & 255) << (8 * k)
            total = (total + word) & (2**64 - 1)
    return total


def mem_tests():
    for mode in ("copy", "write"):
        for access in ("seq", "random"):
            for nt in ([], ["--nt"]):
                d = run(MEM, mode, "--size", 1024, "--pool", "1MiB", "--threads", 2, "--count", 3000, "--access", access, "--verify", *nt)
                if d is None:
                    continue
                label = "raw_mem %s %s %s" % (mode, access, "nt" if nt else "regular")
                check(d["blocks"] == 6000 and d["bytes"] == 6144000, label + ": 2 threads x 3000 blocks of 1 KiB")
                check([t["blocks"] for t in d["per_thread"]] == [3000, 3000], label + ": per thread")
                check(d["verified"] == "yes", label + ": the destination holds the copy / the fill")
                check(d["bus_traffic_per_byte"] == (2 if mode == "copy" else 1) if nt else d["bus_traffic_per_byte"] == (3 if mode == "copy" else 1),
                      label + ": bus traffic per byte")
    # the ways of copying, the blocks fetched ahead and the huge pages change speed, never the memory: each copy is checked in place
    for access in ("seq", "random"):
        for extra in (["--impl", "movsb"], ["--impl", "avx2"], ["--ahead", 3], ["--ahead", 5, "--impl", "avx2"], ["--huge"]):
            d = run(MEM, "copy", "--size", 1024, "--pool", "1MiB", "--threads", 2, "--count", 3000, "--access", access, "--verify", *extra)
            if d is not None:
                label = "raw_mem copy %s %s" % (access, " ".join(map(str, extra)))
                check(d["blocks"] == 6000 and d["verified"] == "yes", label + ": 2 x 3000 blocks, the destination holds the copy")
                check(d["impl"] == (extra[extra.index("--impl") + 1] if "--impl" in extra else "memcpy") and d["huge"] == (extra == ["--huge"]), label + ": the document says what was used")
    d = run(MEM, "write", "--size", 1024, "--pool", "1MiB", "--count", 3000, "--ahead", 2, "--verify")
    if d is not None:
        check(d["verified"] == "yes" and d["ahead"] == 2, "raw_mem write with blocks fetched ahead: the fill is in place")
    d = run(MEM, "copy", "--size", 1024, "--pool", "8MiB", "--count", 10, "--huge")
    if d is not None:
        check(isinstance(d["anon_huge_kb"], int) and d["anon_huge_kb"] >= 0, "raw_mem: the pages that are huge pages are counted")
    # the read mode: the sum of what it read, against the sum of the pool computed here (one pass of 8 blocks of 512 B = 4 KiB, then two)
    for blocks in (8, 20):
        d = run(MEM, "read", "--size", 512, "--pool", 4096, "--count", blocks)
        if d is not None:
            check(d["read_sink"] == pattern_word_sum(4096, blocks, 512), "raw_mem read: the sum of %d blocks is the pool's" % blocks)
    d = run(MEM, "copy", "--size", 4096, "--pool", "1MiB", "--duration", "0.2s", "--warmup", 0, "--cpus", "2")
    if d is not None:
        check(d["blocks"] >= d["blocks_in_window"] > 0 and d["bytes"] == d["blocks"] * 4096, "raw_mem: a window counts blocks, bytes are blocks x size")
    refused(MEM, "move")
    refused(MEM, "copy", "--size", 12)
    refused(MEM, "copy", "--size", 8, "--nt")
    refused(MEM, "copy", "--access", "diagonal")
    refused(MEM, "copy", "--impl", "mmx")
    refused(MEM, "read", "--impl", "movsb")
    refused(MEM, "copy", "--impl", "avx2", "--nt")
    refused(MEM, "copy", "--size", 1024, "--pool", 4096, "--ahead", 4)
    refused(MEM, "copy", "--duration", 0)


# ---------------------------------------------------------------------------------------------------------------- raw_mmsg

def consistent(d, label):
    s, r = d["send"], d["recv"]
    check(r["datagrams"] <= s["datagrams"], label + ": the receiver counts no more than was sent")
    check(d["lost"] == s["datagrams"] - r["datagrams"], label + ": loss is the difference, reported")
    check(sum(t["datagrams"] for t in s["threads"]) == s["datagrams"], label + ": sender threads add up")
    check(sum(t["datagrams"] for t in r["threads"]) == r["datagrams"], label + ": receiver threads add up")


def mmsg_tests():
    # worked example 1 of the page
    d = run(MMSG, "--iov", "20,4096", "--batch", 32, "--count", 1000)
    if d:
        s = d["send"]
        check(s["calls"] == 32 and s["datagrams"] == 1000 and s["bytes"] == 4116000, "example 1: 32 calls, 1000 datagrams, 4 116 000 bytes")
        check(d["config"]["payload"] == 4116 and d["config"]["iovecs"] == 2, "example 1: payload 4116 B in two iovecs")
        consistent(d, "example 1")
    # a lossless one: 1000 datagrams of 1 KiB fit the 4 MiB buffer
    d = run(MMSG, "--iov", 1024, "--batch", 32, "--count", 1000, "--rcvbuf", "4MiB")
    if d:
        check(d["lost"] == 0 and d["recv"]["datagrams"] == 1000 and d["recv"]["bytes"] == 1024000, "1000 x 1 KiB, 4 MiB buffer: nothing lost")
        check(d["recv"]["calls"] >= 1 and d["recv"]["empty_calls"] >= 0, "receiver calls are counted")
    # one to three iovecs, any batch, the pool of calls cycled
    for iov, payload in (("700", 700), ("20,1000", 1020), ("20,1000,3076", 4096)):
        for batch in (1, 7, 64):
            d = run(MMSG, "--iov", iov, "--batch", batch, "--count", 500, "--pool-calls", 3, "--rcvbuf", "4MiB")
            if d:
                s = d["send"]
                label = "iov %s batch %d" % (iov, batch)
                check(s["datagrams"] == 500 and s["calls"] >= math.ceil(500 / batch) and s["bytes"] == 500 * payload, label + ": counts")
                check(s["calls"] == math.ceil(500 / batch) or s["threads"][0]["partial"] > 0, label + ": calls = ceil(count / batch) unless a call was short")
                consistent(d, label)
    # threads and sockets
    d = run(MMSG, "--iov", 512, "--send-threads", 2, "--recv-threads", 2, "--count", 500, "--rcvbuf", "4MiB")
    if d:
        check(d["send"]["datagrams"] == 1000 and [t["datagrams"] for t in d["send"]["threads"]] == [500, 500], "example 2: two senders of 500")
        check(len(set(d["config"]["rx_ports"])) == 2, "example 2: two receive sockets, two ports")
        consistent(d, "example 2")
    d = run(MMSG, "--iov", 512, "--send-threads", 2, "--recv-threads", 2, "--reuseport", "--count", 500, "--rcvbuf", "4MiB")
    if d:
        check(len(set(d["config"]["rx_ports"])) == 1 and len(d["config"]["rx_ports"]) == 2, "reuseport: one port, two sockets")
        check(d["send"]["datagrams"] == 1000, "reuseport: 1000 sent")
        consistent(d, "reuseport")
    d = run(MMSG, "--iov", 512, "--send-threads", 3, "--tx-sockets", 1, "--recv-threads", 2, "--rx-sockets", 1, "--count", 300, "--rcvbuf", "4MiB")
    if d:
        check(d["send"]["datagrams"] == 900 and d["config"]["tx_sockets"] == 1 and d["config"]["rx_sockets"] == 1, "three senders on one socket, two receivers on one")
        consistent(d, "shared sockets")
    d = run(MMSG, "--iov", 512, "--connected", "off", "--count", 400, "--rcvbuf", "4MiB", "--send-dontwait")
    if d:
        check(d["send"]["datagrams"] == 400 and d["config"]["connected"] is False, "addressed datagrams, MSG_DONTWAIT")
        consistent(d, "unconnected")
    d = run(MMSG, "--iov", 512, "--recv-wait", "wait", "--count", 400, "--rcvbuf", "4MiB", "--recv-bytes", 1, "--sndbuf", "1MiB")
    if d:
        check(d["send"]["datagrams"] == 400 and d["lost"] == 0, "waiting receiver, a one-byte buffer: all counted")
    d = run(MMSG, "--iov", 512, "--send-cpus", "2", "--recv-cpus", "4", "--duration", "0.3s", "--warmup", 0, "--linger", "100ms")
    if d:
        check(d["send"]["datagrams"] > 0 and d["window"]["send_datagrams"] <= d["send"]["datagrams"], "a window counts what was sent")
        check(d["cpu_busy"]["send"]["cpus"] == 1 and d["cpu_busy"]["recv"]["cpus"] == 1, "pinned CPUs are read")
        consistent(d, "window")
    # a sender whose receiver never reads: the sender's count is exact, the loss is the receiver's
    sink = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sink.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4096)
    sink.bind(("127.0.0.1", 0))
    d = run(MMSG, "--role", "send", "--to", "127.0.0.1:%d" % sink.getsockname()[1], "--iov", 1024, "--count", 20000)
    sink.setblocking(False)
    got = 0
    try:
        while True:
            sink.recv(65536)
            got += 1
    except BlockingIOError:
        pass
    if d:
        check(d["send"]["datagrams"] == 20000 and d["send"]["calls"] >= 625, "a sender with nobody reading: 20000 datagrams in at least 625 calls")
        check(0 < got < 20000, "the unread socket kept some and dropped the rest (%d)" % got)
        check(d["recv"]["datagrams"] == 0, "role send has no receiver")
    sink.close()
    # the two roles in two processes
    probe = socket.socket()
    probe.bind(("127.0.0.1", 0))
    port = probe.getsockname()[1]
    probe.close()
    rx = subprocess.Popen([MMSG, "--role", "recv", "--listen", "127.0.0.1:%d" % port, "--iov", "1024", "--rcvbuf", "4MiB", "--warmup", "0", "--duration", "1.5s"],
                          stdout=subprocess.PIPE, text=True)
    time.sleep(0.3)
    tx = run(MMSG, "--role", "send", "--to", "127.0.0.1:%d" % port, "--iov", 1024, "--count", 1000)
    out, _ = rx.communicate(timeout=60)
    if tx and rx.returncode == 0:
        r = json.loads(out)
        check(tx["send"]["datagrams"] == 1000 and r["recv"]["datagrams"] == 1000, "two processes: 1000 sent, 1000 received")
    else:
        check(False, "two processes: the receiver exited %s" % rx.returncode)
    # segmentation (UDP_SEGMENT) and its receive side (UDP_GRO)
    p = subprocess.run([MMSG, "--gso", "1200", "--iov", "4800", "--batch", "8", "--count", "64"], capture_output=True, text=True)
    if p.returncode == 0:
        d = json.loads(p.stdout)
        check(d["send"]["datagrams"] == 64 and d["send"]["calls"] == 2 and d["config"]["datagrams_per_message"] == 4, "example 3: 64 datagrams, 2 calls of 8 messages")
        check(d["send"]["bytes"] == 16 * 4800 and d["recv"]["bytes_counted"], "example 3: bytes are 16 messages of 4800")
        consistent(d, "gso")
        d = run(MMSG, "--gso", 1200, "--gro", "--iov", 4800, "--batch", 8, "--count", 64)
        if d:
            check(d["send"]["datagrams"] == 64, "gso with gro: 64 sent")
            check(d["recv"]["datagrams"] <= 64 and d["recv"]["bytes"] <= 16 * 4800, "gso with gro: no more than was sent")
    else:
        skipped.append("raw_mmsg --gso: " + p.stderr.strip())
    refused(MMSG, "--gso", 1200, "--iov", 4800, "--count", 63)
    for bad in (["--iov", "1,2,3,4"], ["--iov", "0"], ["--batch", 0], ["--batch", 2000], ["--send-threads", 1, "--tx-sockets", 2], ["--role", "send"],
                ["--role", "recv", "--duration", 0], ["--duration", 0], ["--connected", "maybe"], ["--recv-wait", "doze"], ["--iov", 70000]):
        refused(MMSG, *bad)


# ---------------------------------------------------------------------------------------------------------------- raw_tcp

def tcp_tests():
    d = run(TCP, "--iov", 4096, "--batch", 4, "--count", 100)
    if d:
        check(d["send"]["bytes"] == 409600 and d["recv"]["bytes"] == 409600 and d["lost"] == 0, "tcp example: 409 600 bytes at both ends, nothing lost")
        check(d["send"]["calls"] >= 25 and (d["send"]["calls"] == 25 or d["send"]["partial"] > 0), "tcp example: 25 calls unless a write was short")
        check(d["recv"]["reads"] >= 7, "tcp example: at least 7 reads of 64 KiB")
    d = run(TCP, "--iov", 1000, "--count", 1100)
    if d:
        check(d["config"]["batch"] == 512 and d["send"]["bytes"] == 1100000 == d["recv"]["bytes"], "tcp default batch: 512 messages a call")
        check(d["send"]["calls"] >= 3, "tcp default batch: 1100 messages are at least 3 calls of 512")
    d = run(TCP, "--iov", "20,1000,3076", "--count", 50)
    if d:
        check(d["config"]["batch"] == 341, "tcp default batch with three iovecs: 341 messages, 1023 iovecs")
    for iov, payload in (("700", 700), ("20,1000", 1020), ("20,1000,3076", 4096)):
        for batch in (1, 5, 300):
            if batch * len(iov.split(",")) > 1024:
                continue
            d = run(TCP, "--iov", iov, "--batch", batch, "--count", 777)
            if d:
                label = "tcp iov %s batch %d" % (iov, batch)
                check(d["send"]["bytes"] == 777 * payload == d["recv"]["bytes"] and d["lost"] == 0, label + ": exact bytes, including the tail call")
    for extra in (["--rcvlowat", "4KiB", "--recv-wait", "wait"], ["--rcvlowat", "64KiB"]):
        d = run(TCP, "--iov", 1000, "--batch", 1, "--count", 777, *extra)
        if d:
            check(d["send"]["bytes"] == 777000 == d["recv"]["bytes"] and d["lost"] == 0 and d["config"]["rcvlowat"] == (4096 if extra[1] == "4KiB" else 65536),
                  "tcp %s: every byte arrives, the end of the stream releases the last (less than the mark)" % " ".join(extra))
    for extra in (["--call", "sendmsg"], ["--nodelay", "off"], ["--recv-wait", "wait", "--read-bytes", 4096], ["--sndbuf", "64KiB", "--rcvbuf", "64KiB"]):
        d = run(TCP, "--iov", 1000, "--batch", 8, "--count", 300, *extra)
        if d:
            check(d["send"]["bytes"] == 300000 == d["recv"]["bytes"] and d["lost"] == 0, "tcp %s: exact bytes" % " ".join(map(str, extra)))
    d = run(TCP, "--iov", 1000, "--send-threads", 2, "--recv-threads", 2, "--count", 200)
    if d:
        check(d["config"]["conns"] == 2 and d["send"]["bytes"] == 400000 == d["recv"]["bytes"], "two connections, two threads each side")
        check([t["bytes"] for t in d["send"]["threads"]] == [200000, 200000], "per sender thread")
    d = run(TCP, "--iov", 1000, "--send-threads", 3, "--recv-threads", 2, "--count", 200)
    if d:
        check(d["config"]["conns"] == 2 and d["send"]["bytes"] == 600000 == d["recv"]["bytes"] and d["lost"] == 0, "three senders on two connections")
    d = run(TCP, "--iov", 1000, "--send-threads", 1, "--recv-threads", 3, "--count", 300)
    if d:
        check(d["config"]["conns"] == 1 and d["send"]["bytes"] == 300000 == d["recv"]["bytes"], "three receivers on one connection add up")
    d = run(TCP, "--iov", 1000, "--duration", "0.3s", "--warmup", 0, "--send-cpus", "2", "--recv-cpus", "4")
    if d:
        check(d["lost"] == 0 and d["send"]["bytes"] == d["recv"]["bytes"] and d["window"]["send_bytes"] > 0, "a window: the stream ends with every byte delivered")
    for bad in (["--iov", "1,2,3,4"], ["--batch", 400, "--iov", "1,2,3"], ["--conns", 3], ["--call", "send"], ["--duration", 0], ["--recv-wait", "doze"], ["--nodelay", "x"]):
        refused(TCP, *bad)


# ---------------------------------------------------------------------------------------------------------------- raw_sctp

def sctp_tests():
    p = subprocess.run([SCTP, "--iov", "64", "--count", "4"], capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        skipped.append("raw_sctp: " + p.stderr.strip())
        return
    d = run(SCTP, "--iov", 1000, "--batch", 8, "--count", 100)
    if d:
        check(d["send"]["messages"] == 100 and d["recv"]["messages"] == 100 and d["lost"] == 0, "sctp example: 100 messages at both ends")
        check(d["send"]["bytes"] == 100000 == d["recv"]["bytes"], "sctp example: 100 000 bytes at both ends")
        check(d["send"]["calls"] >= 13 and (d["send"]["calls"] == 13 or d["send"]["partial"] > 0), "sctp example: 13 calls (7 of 8, one of 4) unless a call was short")
        check(d["recv"]["fragments"] == 0, "sctp example: every message arrived whole")
        check(set(d["sctp_stack"]) == {"fast_retransmits", "t3_retransmits", "t3_expireds", "delayed_sack_expireds"}, "sctp: the counters of the stack are in the document")
        check(d["config"]["sndbuf_requested"] == 4 << 20 and d["config"]["rcvbuf_requested"] == 4 << 20, "sctp: the buffers default to 4 MiB")
    d = run(SCTP, "--iov", 1000, "--batch", 8, "--count", 100, "--recv-bytes", 100)
    if d:
        check(d["recv"]["messages"] == 100 and d["recv"]["fragments"] == 900 and d["lost"] == 0, "sctp pieces: 100 messages read as 1000 pieces, 900 of them not the last")
    for iov, payload in (("700", 700), ("20,1000", 1020), ("20,1000,3076", 4096)):
        for batch in (1, 5, 64):
            d = run(SCTP, "--iov", iov, "--batch", batch, "--count", 333)
            if d:
                label = "sctp iov %s batch %d" % (iov, batch)
                check(d["send"]["messages"] == 333 == d["recv"]["messages"] and d["recv"]["bytes"] == 333 * payload, label + ": exact counts")
    for extra in (["--streams", 4], ["--nodelay", "on"], ["--recv-wait", "wait"], ["--sndbuf", "64KiB", "--rcvbuf", "64KiB"], ["--recv-bytes", "64KiB"]):
        d = run(SCTP, "--iov", 1000, "--batch", 8, "--count", 200, *extra)
        if d:
            check(d["send"]["messages"] == 200 == d["recv"]["messages"] and d["lost"] == 0, "sctp %s: exact counts" % " ".join(map(str, extra)))
    d = run(SCTP, "--iov", 1000, "--send-threads", 2, "--recv-threads", 2, "--count", 150)
    if d:
        check(d["config"]["conns"] == 2 and d["send"]["messages"] == 300 == d["recv"]["messages"], "two associations, two threads each side")
    d = run(SCTP, "--iov", 1000, "--send-threads", 3, "--recv-threads", 2, "--count", 150)
    if d:
        check(d["config"]["conns"] == 2 and d["send"]["messages"] == 450 == d["recv"]["messages"] and d["lost"] == 0, "three senders on two associations")
    d = run(SCTP, "--iov", 1000, "--duration", "0.3s", "--warmup", 0, "--send-cpus", "2", "--recv-cpus", "4")
    if d:
        check(d["lost"] == 0 and d["send"]["messages"] == d["recv"]["messages"] and d["window"]["send_messages"] > 0, "a window: every message delivered")
    for bad in (["--iov", "1,2,3,4"], ["--iov", 70000], ["--batch", 0], ["--conns", 3], ["--duration", 0], ["--recv-wait", "doze"], ["--nodelay", "x"], ["--streams", 0]):
        refused(SCTP, *bad)


def docs_tests():
    """The page of the programs names every option of every program, and the counters its tables list are in the document."""
    import re
    page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "docs", "raw-programs.md")).read()
    for exe in (MEM, MMSG, TCP, SCTP):
        helptext = subprocess.run([exe, "--help"], capture_output=True, text=True).stdout
        for opt in sorted(set(re.findall(r"^\s+(?:-\w,\s+)?(--[a-z][a-z-]+)", helptext, re.M))):
            if opt != "--help":
                check(opt in page, "docs/raw-programs.md names %s of %s" % (opt, os.path.basename(exe)))
    d = run(MMSG, "--iov", 64, "--count", 64)
    if d:
        for counter in ("calls", "datagrams", "bytes"):
            check(counter in d["send"], "send.%s is in the document" % counter)
        for counter in ("calls", "empty_calls", "datagrams", "bytes"):
            check(counter in d["recv"], "recv.%s is in the document" % counter)
        for key in ("lost", "lost_in_window", "window", "rates", "cpu", "cpu_busy", "config"):
            check(key in d, "%s is in the document" % key)


def main():
    docs_tests()
    mem_tests()
    mmsg_tests()
    tcp_tests()
    sctp_tests()
    for s in skipped:
        print("SKIPPED: " + s)
    if failures:
        print("%d failure(s)" % len(failures))
        return 1
    print("raw programs: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
