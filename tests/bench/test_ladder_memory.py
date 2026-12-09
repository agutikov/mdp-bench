#!/usr/bin/env python3
"""test_ladder_memory.py RAW_MEM

Self-test of tools/bench/ladder_memory.py (the memory rung of the ladder), nothing measured: the list of cells is complete and has no
cell twice, every thread count has its own CPUs (no two hardware threads of a core except in the cell that asks for all of them), the
pools of a cell fit the memory the host has, every cell's command line is accepted by raw_mem (run here on a small pool, a few blocks), and
a take over a stand-in program has every cell `rounds` times, the order of the cells reversed in the second round, a cell that failed
listed with its reason, and a host with too little memory refused before anything runs.
"""
import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
import ladder_memory as lm  # noqa: E402

RAW_MEM = sys.argv[1]
failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("  FAILED: " + what)


def test_list():
    cs = lm.cells()
    check(len({c.key for c in cs}) == len(cs), "no cell twice")
    dram = {(c.size, c.threads) for c in cs if c.group == "dram"}
    check(dram == {(s, t) for s in lm.SIZES for t, _ in lm.SETS}, "copy through memory at every size by every thread count")
    check(lm.SIZES == (64, 1024, 4096, 65536, 1048576) and [t for t, _ in lm.SETS] == ["1", "2", "4", "8", "16", "24", "32"], "the sizes and thread counts that were asked for")
    check({(c.mode, c.size, c.threads) for c in cs if c.group == "pass" and not c.extra and c.pool == lm.DRAM_POOL or c.pool == lm.DRAM_POOL_MANY and c.group == "pass"}
          >= {(m, s, t) for m in ("read", "write") for s in lm.PASS_SIZES for t in ("1", "32")}, "a pass that reads and one that writes, one thread and all")
    check({c.threads for c in cs if c.group == "cache" and c.size == 1024} == {t for t, _ in lm.SETS}, "copy in cache at 1 KiB by every thread count")
    for name, cpus in lm.SETS:
        check(len(cpus) == int(name) and len(set(cpus)) == len(cpus), "%s threads are on %s CPUs of their own" % (name, name))
        if name != "32":
            siblings = [(a, b) for a in cpus for b in cpus if a < 16 and b < 16 and a != b and a // 2 == b // 2]
            check(not siblings, "%s threads: no two on the hardware threads of one core: %s" % (name, siblings))
        check(0 not in cpus or name in ("8", "16", "24", "32"), "CPU 0, which takes the interrupts, is used only when 8 or more cores are")
    check(lm.SETS[3][1][-1] == 0, "CPU 0 is the last of the 8 performance cores")
    check(all(c.footprint() <= 8 << 30 for c in cs), "no cell takes more than 8 GiB of pools")
    check(all(pool_ok(c) for c in cs), "a pool is a whole number of blocks and holds more than the number of blocks fetched ahead")


def pool_ok(c):
    blocks = lm.pool_bytes(c.pool) // c.size
    ahead = int(c.extra[c.extra.index("--ahead") + 1]) if "--ahead" in c.extra else 0
    return blocks * c.size == lm.pool_bytes(c.pool) and blocks > ahead


def test_commands():
    seen = set()
    for c in lm.cells():
        shape = (c.mode, c.size if c.size in (64, 1 << 20) else 1024, tuple(c.extra), c.group)
        if shape in seen:
            continue
        seen.add(shape)
        args = c.args()
        i = args.index("--pool")
        args[i + 1] = "8MiB"
        j = args.index("--duration")
        args[j:j + 4] = ["--count", "20"]
        args[args.index("--threads") + 1] = 2
        args[args.index("--cpus") + 1] = ""
        args = [a for k, a in enumerate(args) if not (args[k - 1] == "--cpus" and a == "") and a != "--cpus"]
        p = subprocess.run([RAW_MEM] + [str(a) for a in args], capture_output=True, text=True, timeout=60)
        check(p.returncode == 0, "raw_mem accepts the command of %s: %s" % (c.key, p.stderr.strip()[:200]))


class FakeHost:
    """Stand-ins for the parts of ladder.py the take uses."""

    def __init__(self, fail=()):
        self.ran, self.fail = [], set(fail)
        self.hostenv = self
        self.rounds_seen = {}

    def busy_share(self, cpus, seconds):
        return 0.0

    def fingerprint(self):
        return {"fake": True}

    def measured(self, label, fn, log=None, **_):
        result = fn()
        return {"result": result, "before": {"load": [0.1]}, "reasons": [], "discarded": []}

    def run_raw(self, exe, args):
        key = (args[0], args[args.index("--size") + 1], args[args.index("--threads") + 1], tuple(args[args.index("--warmup") + 2:]))
        self.ran.append(key + (args[args.index("--pool") + 1],))
        if len(self.ran) in self.fail:
            raise RuntimeError("raw_mem exited 1: a stand-in failure")
        t = args[args.index("--threads") + 1]
        return {"blocks_per_s": 1e6, "payload_gbytes_per_s": 1.0, "window_s": 2.0, "anon_huge_kb": 0, "blocks_in_window": 2000000,
                "per_thread": [{"blocks": 10 + i} for i in range(t)], "verified": "not asked"}

    def path(self, name):
        return RAW_MEM


def test_take():
    host = FakeHost(fail=(3,))
    real = lm.mem_available_bytes
    lm.mem_available_bytes = lambda: 30 << 30
    try:
        doc = lm.take(host, host, rounds=2, rest=0, only={"cache", "limit"}, sleep=lambda s: None, log=io.StringIO())
    finally:
        lm.mem_available_bytes = real
    chosen = [c for c in lm.cells() if c.group in ("cache", "limit")]
    check([c["key"] for c in doc["cells"]] == [c.key for c in chosen], "the document has the cells asked for, in the order of the list")
    check(all(len(c["runs"]) + len(c["failed"]) == 2 for c in doc["cells"]), "every cell was run in each of the 2 rounds")
    failed = [c for c in doc["cells"] if c["failed"]]
    check(len(failed) == 1 and failed[0]["failed"][0]["round"] == 1 and "stand-in failure" in failed[0]["failed"][0]["why"], "a cell that failed is listed with its round and reason")
    n = len(chosen)
    first, second = host.ran[:n], host.ran[n:]
    check(len(first) == n and len(second) == n, "each round ran every cell once")
    check(second == first[::-1], "the second round runs the cells in the reverse order")
    run = doc["cells"][-1]["runs"][0]
    check(run["thread_blocks_least"] == 10 and run["thread_blocks_most"] == 10 + len(chosen[-1].cpus) - 1 and "payload_gbytes_per_s" in run, "a run keeps its rates and the least and most blocks of a thread")
    lm.mem_available_bytes = lambda: 3 << 30
    try:
        lm.take(host, host, rounds=1, rest=0, only={"dram"}, sleep=lambda s: None, log=io.StringIO())
        check(False, "a host with too little memory is refused")
    except SystemExit as e:
        check("pools" in str(e), "a host with too little memory is refused before a run: %s" % e)
    finally:
        lm.mem_available_bytes = real


test_list()
test_commands()
test_take()
if failures:
    print("%d failure(s)" % len(failures))
    sys.exit(1)
print("ladder memory: ok")
