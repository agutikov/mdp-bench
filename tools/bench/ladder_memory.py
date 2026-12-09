"""ladder_memory.py: rung m of the ladder of raw limits, the memory of the host at the sizes the library copies and above.

What one thread and what all of them get from the memory with `raw_mem` (docs/raw-programs.md), so that a copy of 1 KiB is read against the
most the memory gives and not against a model of something else:

  dram    copy by memcpy of blocks of 64 B, 1 KiB, 4 KiB, 64 KiB and 1 MiB, walking pools far beyond the caches, by 1, 2, 4, 8, 16 threads,
          24 (one on every physical core) and 32 (one on every hardware thread)
  cache   the same at 1 KiB inside the L2 (128 KiB of each pool)
  pass    a pass that only reads and a pass that only writes (memset), 1 KiB and 1 MiB blocks, the same threads; in cache for 1 and 32 threads
  limit   what limits one thread at 1 KiB: the order of the blocks, blocks fetched ahead, the way the copy is made, stores around the cache,
          huge pages, a pool in the L3; and three of those with 8 and with 32 threads

Placement: thread i on the i-th CPU of its list. The first 8 threads are on the 8 performance cores, one thread each (CPU 0, which takes
the interrupts, last); 16 adds 8 of the 16 efficiency cores; 24 is every physical core; 32 every hardware thread, the performance cores'
siblings included. The cells of a round are in one order, the next round in the reverse, three rounds; between two cells the host rests.
The document (default results/ladder/memory.json) holds every run with its command, the pages that were huge pages, the busy share of its
CPUs just before it, and the package temperature before and after.

  ladder.py take --rungs m [--seconds S]
"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROUNDS = 3
SECONDS = 2.0
WARMUP = 0.5
REST = 2.0                       # seconds between two cells, to let the package cool, and 3 times that after a cell of 16 threads or more
QUIET_SHARE = 0.10               # a cell waits, a few times, while more than this of its CPUs is busy with something else
SIZES = (64, 1024, 4096, 65536, 1 << 20)
PASS_SIZES = (1024, 1 << 20)
PERFORMANCE_CORES = [2, 4, 6, 8, 10, 12, 14, 0]    # one hardware thread of each; CPU 0 (interrupts) last
EFFICIENCY_CORES = list(range(16, 32))
SETS = [("1", PERFORMANCE_CORES[:1]), ("2", PERFORMANCE_CORES[:2]), ("4", PERFORMANCE_CORES[:4]), ("8", PERFORMANCE_CORES),
        ("16", PERFORMANCE_CORES + EFFICIENCY_CORES[:8]), ("24", PERFORMANCE_CORES + EFFICIENCY_CORES), ("32", list(range(32)))]
DESCRIPTIONS = {"1": "1 performance core", "2": "2 performance cores", "4": "4 performance cores", "8": "8 performance cores (all of them)",
                "16": "8 performance + 8 efficiency cores", "24": "every physical core: 8 performance + 16 efficiency",
                "32": "every hardware thread: the siblings of the performance cores too"}
FEW = ("1", "8", "32")
DRAM_POOL = "256MiB"             # of each of the source and the destination, a thread; 24 and 32 threads take half (the memory of the host is 32 GiB)
DRAM_POOL_MANY = "128MiB"
CACHE_POOL = "128KiB"            # in the 2 MiB L2 of a performance core, and in the 4 MiB that four efficiency cores share
L3_POOL = "8MiB"                 # 16 MiB for a thread, in the 36 MiB L3 (and not in the L2)
MIB = 1 << 20


class Cell:
    def __init__(self, key, group, mode, size, threads, pool=None, extra=()):
        self.key, self.group, self.mode, self.size, self.threads = key, group, mode, size, threads
        self.pool = pool or (DRAM_POOL if int(threads) <= 16 else DRAM_POOL_MANY)
        self.extra = list(extra)
        self.cpus = dict(SETS)[threads]

    def footprint(self):
        """Bytes of memory the cell's pools take."""
        return 2 * pool_bytes(self.pool) * len(self.cpus)

    def args(self, seconds=SECONDS, warmup=WARMUP):
        return [self.mode, "--size", self.size, "--pool", self.pool, "--threads", len(self.cpus), "--cpus", ",".join(str(c) for c in self.cpus),
                "--duration", "%gs" % seconds, "--warmup", "%gs" % warmup] + self.extra


def pool_bytes(text):
    for suffix, factor in (("GiB", 1 << 30), ("MiB", MIB), ("KiB", 1 << 10)):
        if text.endswith(suffix):
            return int(text[:-len(suffix)]) * factor
    return int(text)


def cells():
    out = []
    for size in SIZES:
        for name, _ in SETS:
            out.append(Cell("dram-copy-%d-t%s" % (size, name), "dram", "copy", size, name))
    for name, _ in SETS:
        out.append(Cell("cache-copy-1024-t%s" % name, "cache", "copy", 1024, name, pool=CACHE_POOL))
    for mode in ("read", "write"):
        for size in PASS_SIZES:
            for name, _ in SETS:
                out.append(Cell("dram-%s-%d-t%s" % (mode, size, name), "pass", mode, size, name))
        for name in ("1", "32"):
            out.append(Cell("cache-%s-1024-t%s" % (mode, name), "pass", mode, 1024, name, pool=CACHE_POOL))
    for name in ("1", "8", "32"):
        out.append(Cell("dram-write-nt-%d-t%s" % (MIB, name), "pass", "write", MIB, name, extra=["--nt"]))
    out += [Cell("limit-random-t1", "limit", "copy", 1024, "1", extra=["--access", "random"]),
            Cell("limit-l3-t1", "limit", "copy", 1024, "1", pool=L3_POOL)]
    for ahead in (2, 8, 32):
        out.append(Cell("limit-ahead%d-t1" % ahead, "limit", "copy", 1024, "1", extra=["--ahead", str(ahead)]))
    for impl in ("movsb", "avx2"):
        out.append(Cell("limit-%s-t1" % impl, "limit", "copy", 1024, "1", extra=["--impl", impl]))
    for name in FEW:
        out += [Cell("limit-nt-t%s" % name, "limit", "copy", 1024, name, extra=["--nt"]),
                Cell("limit-huge-t%s" % name, "limit", "copy", 1024, name, extra=["--huge"])]
    for name in ("8", "32"):
        out.append(Cell("limit-ahead8-t%s" % name, "limit", "copy", 1024, name, extra=["--ahead", "8"]))
    return out


def mem_available_bytes():
    with open("/proc/meminfo") as f:
        for line in f:
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) * 1024
    return None


def file_text(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return None


def package_temperature():
    """The x86 package temperature, degrees, or None."""
    base = "/sys/class/thermal"
    try:
        zones = sorted(os.listdir(base))
    except OSError:
        return None
    for z in zones:
        if file_text("%s/%s/type" % (base, z)) == "x86_pkg_temp":
            raw = file_text("%s/%s/temp" % (base, z))
            return int(raw) / 1000.0 if raw else None
    return None


def settings():
    """What the document says of the host's memory settings."""
    def text(cmd):
        return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()
    return {"thp_enabled": file_text("/sys/kernel/mm/transparent_hugepage/enabled"), "thp_defrag": file_text("/sys/kernel/mm/transparent_hugepage/defrag"),
            "mem_available_bytes": mem_available_bytes(), "l1d": text("lscpu | sed -n 's/^L1d cache: *//p'"), "l2": text("lscpu | sed -n 's/^L2 cache: *//p'"),
            "l3": text("lscpu | sed -n 's/^L3 cache: *//p'"), "dimm": "DDR5-5600, two channels (the peak is tools/memory_bound.py's)",
            "performance_cores": "0-15 (2 hardware threads each)", "efficiency_cores": "16-31"}


def compact(result, cell):
    """What a run keeps: the rates, the huge pages, the least and most blocks of a thread."""
    per = [t["blocks"] for t in result["per_thread"]]
    keys = ("blocks_per_s", "payload_gbytes_per_s", "window_s", "anon_huge_kb", "blocks_in_window")
    out = {k: result[k] for k in keys}
    out.update({"thread_blocks_least": min(per), "thread_blocks_most": max(per), "verified": result["verified"]})
    return out


def take(progs, ladder, rounds=ROUNDS, seconds=SECONDS, warmup=WARMUP, rest=REST, only=None, checkpoint=None, log=sys.stderr, sleep=time.sleep):
    """The document of the memory: every cell `rounds` times, the order of the cells reversed in every other round."""
    chosen = [c for c in cells() if only is None or c.key in only or c.group in only]
    exe = progs.path("raw_mem")
    out = {"schema": 1, "rounds": rounds, "seconds": seconds, "warmup": warmup, "rest_s": rest, "sizes": list(SIZES), "settings": settings(),
           "sets": [{"threads": name, "cpus": cpus, "what": DESCRIPTIONS[name]} for name, cpus in SETS], "fingerprint": ladder.fingerprint(),
           "cells": [{"key": c.key, "group": c.group, "mode": c.mode, "size": c.size, "threads": c.threads, "pool": c.pool, "extra": c.extra,
                      "command": ["raw_mem"] + [str(a) for a in c.args(seconds, warmup)], "runs": [], "failed": []} for c in chosen]}
    for n in range(1, rounds + 1):
        order = list(zip(chosen, out["cells"]))
        if n % 2 == 0:
            order.reverse()
        for cell, row in order:
            room = mem_available_bytes()
            if room is not None and room < cell.footprint() + (2 << 30):
                raise SystemExit("ladder: %s needs %d MiB for its pools, %d MiB are available (and 2 GiB are left to the rest of the host)" % (
                    cell.key, cell.footprint() >> 20, room >> 20))
            busy = None
            for _ in range(10):
                busy = ladder.hostenv.busy_share(cell.cpus, 0.3)
                if busy is None or busy <= QUIET_SHARE:
                    break
                sleep(2)
            before = package_temperature()
            try:
                got = ladder.measured("%s round %d" % (cell.key, n), lambda cell=cell: ladder.run_raw(exe, cell.args(seconds, warmup)), log=log)
            except (RuntimeError, subprocess.TimeoutExpired, OSError, KeyError, ValueError) as e:
                row["failed"].append({"round": n, "why": str(e)[-500:]})
                print("ladder: %s round %d FAILED: %s" % (cell.key, n, e), file=log)
                continue
            run = dict(compact(got["result"], cell), round=n, busy_before=busy, temperature_before=before, temperature_after=package_temperature(),
                       load=got["before"].get("load"), reasons=got["reasons"], discarded=got["discarded"])
            row["runs"].append(run)
            print("ladder: %s round %d: %.2f GB/s, %.2f M/s" % (cell.key, n, run["payload_gbytes_per_s"], run["blocks_per_s"] / 1e6), file=log)
            log.flush()
            sleep(rest * (3 if len(cell.cpus) >= 16 else 1))
        if checkpoint:
            checkpoint(out)
    out["settings_end"] = {"mem_available_bytes": mem_available_bytes(), "temperature": package_temperature()}
    return out
