#!/usr/bin/env python3
"""test_ladder_examples.py

Self-test of tools/bench/ladder_examples.py without a measurement: the report of the blockfile client is read into its numbers, a run whose
check failed is not read as one, the CPU of a window is interpolated from the readings around its ends, the file of the blockfile server is
refused anywhere but in memory, and every case names programs that exist in the library's examples. Nothing here reads a clock or runs an
example.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
import ladder_examples as ex  # noqa: E402

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("  FAILED: " + what)


REPORT = """4 connections x 128 outstanding, 70 % reads, 6.0 s, 16384 blocks
read   3000000 ops  500000 IOPS  1953.1 MiB/s  p50 319 us  p99 575 us
write  1200000 ops  200000 IOPS  781.2 MiB/s  p50 351 us  p99 639 us
write confirmations: 1200000 writes in 100000 messages (12.0 each)
failed: 0 timeouts, 0 error replies
checked: 3000000 blocks read, 38000 never written, 0 wrong
"""


def test_report():
    got = ex.parse_blockfile(REPORT)
    check(got is not None and got["connections"] == 4 and got["depth"] == 128 and got["blocks"] == 16384, "the header line is read")
    check(abs(got["ops_per_s"] - 700000) < 1, "the operations a second are those of reads and writes together: %s" % got["ops_per_s"])
    check(got["read"]["p99_us"] == 575 and got["write"]["p50_us"] == 351 and got["confirmations"] == 100000, "latencies and confirmations are read")
    check(got["wrong"] == 0 and got["timeouts"] == 0 and got["error_replies"] == 0 and got["checked_blocks"] == 3000000, "the failures and the check are read")
    bad = ex.parse_blockfile(REPORT.replace("0 wrong", "7 wrong").replace("0 timeouts, 0 error", "2 timeouts, 1 error"))
    check(bad["wrong"] == 7 and bad["timeouts"] == 2 and bad["error_replies"] == 1, "a wrong block and failed requests are counted, not lost")
    check(ex.parse_blockfile("usage: blockfile_client") is None, "a report that is not one is not read")


def test_window():
    series = [(float(t), {"p": {"a": t * 1000, "b": t * 500}}) for t in range(0, 11)]
    cost = ex.window_cost(series, 2.5, 7.5, 100)
    check(cost == {"p": {"a": 50.0, "b": 25.0}}, "the CPU of a window is the difference of the readings at its ends over its operations: %s" % cost)
    check(ex.window_cost(series, 2.5, 11.5, 100) is None, "a window past the last reading has no cost")


def test_memory_only():
    try:
        ex.tmpfs(os.path.join(ROOT, "tools"))
        refused = False
    except RuntimeError:
        refused = True
    on_disk = ex.subprocess.run(["stat", "-f", "-c", "%T", os.path.join(ROOT, "tools")], capture_output=True, text=True).stdout.strip() not in ("tmpfs", "ramfs")
    check(refused == on_disk, "the file of the server is refused on a file system that is not memory (this tree is on %s)" % ("a drive" if on_disk else "memory"))
    check(ex.tmpfs("/dev/shm") is None, "and accepted in /dev/shm")


def test_cases():
    keys = [c.key for c in ex.cases()]
    check(len(keys) == len(set(keys)) and {"echo", "stream", "blockfile", "blockfile-simple", "filecopy"} <= set(keys), "the cases are the examples that have a load, each key once: %s" % keys)
    check(set(ex.ALLOC_COUNTS) == {"echo", "stream", "blockfile", "filecopy"}, "every example has the two lengths of its allocation runs")
    source = ex.subprocess.run([os.path.join(ROOT, "tools", "mdp_tree.py"), "source"], capture_output=True, text=True, check=True).stdout.strip()
    for case in ex.cases():
        for need in case.needs:
            folder, program = need.split("/")
            meson = os.path.join(source, "examples", folder, "meson.build")
            check(os.path.exists(meson) and ("'%s'" % program) in open(meson).read(), "the program %s the case %s needs is built by the example" % (need, case.key))
    check(all("--check" in c.how["args"] for c in ex.cases() if c.kind == "blockfile"), "every blockfile load is checked")


test_report()
test_window()
test_memory_only()
test_cases()
if failures:
    print("%d failure(s)" % len(failures))
    sys.exit(1)
print("ladder_examples: ok")
