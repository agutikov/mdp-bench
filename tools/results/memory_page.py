"""The memory section of the ladder page (tools/results/ladder_page.py): what the host's memory gives to a copy of 1 KiB and of other sizes, by one
thread and by all of them, from the committed take results/ladder/memory.json (`raw_mem`, tools/bench/ladder_memory.py).

Nothing is measured here. The sums are made from the take, and the claims that the text makes of it are tested on it (`claims`, held by
`tools/results/ladder_page.py --check`): a sentence of the section is true because the check fails when the take stops saying it.
"""
import statistics

import memory_bound as mb

KIB, MIB = 1024, 1 << 20
COPY_TRAFFIC, COPY_TRAFFIC_WA = 2, 3  # a copy reads each byte once and writes it once; a store that misses may read its line first as well
LINE = 6e6                           # messages a second between one pair, of 1 KiB
TAKE_COMMAND = "tools/bench/ladder.py take --rungs m"
THREADS = ("1", "2", "4", "8", "16", "24", "32")
SIZE_NAMES = {64: "64 B", 1024: "1 KiB", 4096: "4 KiB", 65536: "64 KiB", MIB: "1 MiB"}


def peak():
    """The theoretical peak of the memory bus, bytes a second."""
    return mb.bus_bytes_per_s()


class Cell:
    """One cell of the take: its runs and their medians."""

    def __init__(self, c):
        self.key, self.group, self.mode, self.size, self.threads, self.pool = c["key"], c["group"], c["mode"], c["size"], c["threads"], c["pool"]
        self.command, self.runs, self.extra = " ".join(c["command"]), c["runs"], c["extra"]
        self.gb = [r["payload_gbytes_per_s"] for r in self.runs]
        self.rate = [r["blocks_per_s"] for r in self.runs]
        self.n = len(self.runs)
        self.median = statistics.median(self.gb) if self.gb else None
        self.least, self.most = (min(self.gb), max(self.gb)) if self.gb else (None, None)
        self.rate_median = statistics.median(self.rate) if self.rate else None
        self.rate_least, self.rate_most = (min(self.rate), max(self.rate)) if self.rate else (None, None)
        self.huge_kb = statistics.median([r["anon_huge_kb"] for r in self.runs]) if self.runs else None

    def gb_text(self):
        return "-" if self.median is None else "%.1f (%.1f..%.1f)" % (self.median, self.least, self.most)

    def rate_text(self):
        if self.rate_median is None:
            return "-"
        if self.rate_median < 1e5:
            return "%.1f k (%.1f..%.1f)" % (self.rate_median / 1e3, self.rate_least / 1e3, self.rate_most / 1e3)
        return "%.2f M (%.2f..%.2f)" % (self.rate_median / 1e6, self.rate_least / 1e6, self.rate_most / 1e6)


class Memory:
    def __init__(self, doc):
        self.doc = doc
        self.cells = {c["key"]: Cell(c) for c in doc["cells"]}

    def get(self, key):
        return self.cells[key]

    def copy(self, size, threads):
        return self.cells["dram-copy-%d-t%s" % (size, threads)]

    def best_copy(self):
        """The cell of memcpy through memory with the most bytes copied a second."""
        return max((c for c in self.cells.values() if c.group == "dram"), key=lambda c: c.median)

    def best_at(self, size):
        return max((c for c in self.cells.values() if c.group == "dram" and c.size == size), key=lambda c: c.median)

    def read_limit(self):
        """The most bytes a second a pass that only reads got, GB/s, and its cell: the bus's read limit as measured."""
        c = max((c for c in self.cells.values() if c.mode == "read" and c.pool in ("256MiB", "128MiB")), key=lambda c: c.median)
        return c.median, c

    def write_limit(self):
        c = max((c for c in self.cells.values() if c.mode == "write" and c.pool in ("256MiB", "128MiB") and not c.extra), key=lambda c: c.median)
        return c.median, c


def millions(x):
    return "%.2f M" % (x / 1e6)


def ratio(a, b):
    return "%.0f %%" % (100 * a / b)


def share(x, of):
    return "%.0f %%" % (100 * x / of)


def span(gb, of_gb):
    """The bus traffic of `gb` GB/s of bytes copied (2 to 3 bytes a byte) as a share of `of_gb`: "least..most %"."""
    return "%.0f..%.0f %%" % (100 * gb * COPY_TRAFFIC / of_gb, 100 * gb * COPY_TRAFFIC_WA / of_gb)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def pool_text(doc):
    from_threads = {c["threads"]: c["pool"] for c in doc["cells"] if c["group"] == "dram"}
    return from_threads


def claims(doc):
    """The sentences the section says about the take, each with the test that makes it true: [(sentence, holds)]. --check fails on one that does not."""
    m = Memory(doc)
    one = m.copy(KIB, "1").median
    read, _ = m.read_limit()
    best = m.best_copy()
    big = [m.copy(s, "1").median for s in (4096, 65536, MIB)]
    huge, ahead = m.get("limit-huge-t1").median, m.get("limit-ahead8-t1").median
    out = [
        ("one thread copies 4 KiB, 64 KiB and 1 MiB blocks at the rate of 1 KiB blocks, within 10 %", all(abs(b / one - 1) <= 0.10 for b in big)),
        ("huge pages change one thread's copy of 1 KiB by less than 10 %", abs(huge / one - 1) < 0.10),
        ("fetching 8 blocks ahead changes one thread's copy of 1 KiB by less than 25 %", abs(ahead / one - 1) < 0.25),
        ("one thread's copy at 1 KiB puts less than 60 % of the bus's measured read limit on the bus (3 bytes a byte)", one * COPY_TRAFFIC_WA < 0.6 * read),
        ("8 threads copy at least 1.8 times what 1 thread does", m.copy(KIB, "8").median >= 1.8 * one),
        ("the all-thread copy of 1 KiB carries, as traffic with write-allocate, at least 80 % of the measured read limit", m.copy(KIB, "32").median * COPY_TRAFFIC_WA >= 0.8 * read),
        ("a pass that only reads, by all threads, gets at least 80 % of the theoretical peak", read * 1e9 >= 0.8 * peak()),
        ("the best copy is by more than one thread", int(best.threads) > 1),
        ("the best copy's bus traffic would be more than the peak at 3 bytes a byte, so that copy does not read the destination lines first (it is at 2 bytes a byte)", best.median * COPY_TRAFFIC_WA * 1e9 > peak() > best.median * COPY_TRAFFIC * 1e9),
        ("the copy of 1 KiB by 16, 24 and 32 threads is within 15 % of what 8 threads copy", all(abs(m.copy(KIB, t).median / m.copy(KIB, "8").median - 1) <= 0.15 for t in ("16", "24", "32"))),
        ("a pass that only reads gets from 4 cores at least 2.3 times what it gets from one", m.get("dram-read-1024-t4").median >= 2.3 * m.get("dram-read-1024-t1").median),
        ("stores that skip the read of the destination line gain more than 10 % at 1 KiB, one thread", m.get("limit-nt-t1").median > 1.1 * one),
        ("a random order of the blocks loses more than 20 % at 1 KiB, one thread", m.get("limit-random-t1").median < 0.8 * one),
        ("one thread copies in cache at least 3 times what it copies through memory at 1 KiB", m.get("cache-copy-1024-t1").median >= 3 * one),
    ]
    return out


def failed_claims(doc):
    return [s for s, ok in claims(doc) if not ok]


def of_the_model(doc, size, rate, in_cache=False):
    """What 'Of the model' says of a row of memory (one thread, one copy of `size` bytes at `rate` a second): the bus traffic of its copies against the peak
    of the bus, and the rate against the best copy of that size by any number of threads."""
    m = Memory(doc)
    bytes_s = rate * size
    best = m.best_at(size)
    if in_cache:
        return "none of it on the bus (the data stays in cache); %.1f times the best copy of this size through memory (%s threads)" % (bytes_s / (best.median * 1e9), best.threads)
    return "%s of the bus peak as traffic (2 to 3 bytes a byte copied), %s of the best copy of this size (%s threads)" % (
        span(bytes_s / 1e9, peak() / 1e9), share(bytes_s, best.median * 1e9), best.threads)


def settings_text(doc):
    s, fp = doc["settings"], doc["fingerprint"]["state"]
    pools = pool_text(doc)
    runs = [r for c in doc["cells"] for r in c["runs"]]
    temps = [r["temperature_after"] for r in runs if r.get("temperature_after") is not None]
    busy = [r["busy_before"] or 0 for r in runs]
    discarded = sum(len(r["discarded"]) for r in runs)
    spread = max((c.most - c.least) / c.median for c in Memory(doc).cells.values() if c.median)
    return ("Conditions: `raw_mem copy`, a block walked through each thread's own source and destination pool in order, the pools touched once before the window; **pools of %s each, a "
            "thread, for 1 to 16 threads and %s for 24 and 32** (far beyond the %s of L3); %g s window after %g s warm-up; %d rounds of all %d cells, the second round in the reverse "
            "order, %g s of rest between two cells (three times that after 16 threads or more); the figure is the median of the rounds with the least and the most. Threads: %s. "
            "Host at the start: mains power %s, platform profile %s, governor %s. Transparent huge pages `%s`, `defrag` `%s`; caches L1d %s, L2 %s, L3 %s; peak of the bus "
            "%.1f GB/s (`tools/results/memory_bound.py`). The package temperature read just after a run was %.0f degrees at the median and %.0f at the most (the rounds of a cell differ by "
            "%.1f %% at the most, so no cell shows a throttled round); the busiest share of a cell's CPUs that something else kept busy just before it was %.0f %%; %d runs were "
            "discarded for mains power." % (
                pools["1"], pools["32"], s["l3"].split(" (")[0], doc["seconds"], doc["warmup"], doc["rounds"], len(doc["cells"]), doc["rest_s"],
                "; ".join("%s: %s" % (x["threads"], x["what"]) for x in doc["sets"]), "online" if fp["ac_online"] else "OFFLINE", fp["platform_profile"],
                ", ".join("%s x%d" % kv for kv in sorted(fp["governor"].items())), s["thp_enabled"], s["thp_defrag"], s["l1d"], s["l2"], s["l3"], peak() / 1e9,
                statistics.median(temps), max(temps), 100 * spread, 100 * max(busy), discarded))


def copy_tables(m):
    rows, rates = [], []
    best = m.best_copy()
    for t in THREADS:
        cells = [m.copy(s, t) for s in SIZE_NAMES]
        rows.append([t] + [("**%s**" if c is best else "%s") % c.gb_text() for c in cells])
        rates.append([t] + ["%.2f M" % (c.rate_median / 1e6) if c.rate_median < 1e8 else "%.0f M" % (c.rate_median / 1e6) for c in cells])
    head = ["Threads"] + list(SIZE_NAMES.values())
    return ["**Bytes copied a second, GB/s** (median, least..most of the rounds; the most of the table in bold):", ""] + table(head, rows) + \
           ["**Copies a second** (median):", ""] + table(head, rates)


def headline(m, row1):
    read, rcell = m.read_limit()
    rows = []
    entries = [("the most any block size and thread count gave", m.best_copy()), ("one thread, 1 KiB (the library's granularity)", m.copy(KIB, "1")),
               ("one thread, 1 MiB", m.copy(MIB, "1")), ("all 8 performance cores, 1 KiB", m.copy(KIB, "8")),
               ("all 24 physical cores, 1 KiB", m.copy(KIB, "24")), ("all 32 hardware threads, 1 KiB", m.copy(KIB, "32"))]

    def row(label, rate_text, t, command):
        return [label, rate_text, "%.1f" % t, "%.1f / %.1f" % (t * COPY_TRAFFIC, t * COPY_TRAFFIC_WA), span(t, peak() / 1e9), span(t, read), command]
    for what, c in entries:
        rows.append(row("%s: blocks of %s, %s thread%s" % (what, SIZE_NAMES[c.size], c.threads, "" if c.threads == "1" else "s"), c.rate_text(), c.median, "`%s`" % c.command))
    if row1 is not None:
        rows.insert(2, row("the row 1 of the ladder: one thread, 1 KiB, 256 MiB (the levels' take)", row1.rate_text(), row1.rate * KIB / 1e9,
                           "`raw_mem copy --size 1024 --pool 256MiB` (`tools/bench/ladder.py take --rungs k --only mem`)"))
    return ["**The most the memory gave a copy, and where the one thread and the row 1 stand.** The bus carries 2 bytes for each byte copied (it is read, it is written) and 3 when the store "
            "reads its line first (write-allocate); the two are the ends of each range. **Of the peak**: over %.1f GB/s. **Of the read limit**: over the most that a pass that only reads got "
            "(%.1f GB/s, `%s`). A range that passes 100 %% says that its upper end does not apply: the best copy cannot be moving 3 bytes a byte over this bus, so it does not read the "
            "destination lines first." % (peak() / 1e9, read, rcell.command), ""] + table(
        ["What", "Copies a second", "GB/s copied", "Bus GB/s: x2 / x3", "Of the peak: x2..x3", "Of the read limit: x2..x3", "Command"], rows)


def cache_table(m):
    rows = []
    for t in THREADS:
        c, d = m.get("cache-copy-1024-t%s" % t), m.copy(KIB, t)
        rows.append([t, c.rate_text(), c.gb_text(), d.gb_text(), "%.1f" % (c.median / d.median), "`%s`" % c.command])
    return ["**In cache: 1 KiB blocks in pools of 128 KiB** (source and destination, a thread: inside the L2 of a core; the 24 and 32 threads include the efficiency cores, which share an L2 four to a cluster):", ""] + table(
        ["Threads", "Copies a second", "GB/s copied", "Through memory, GB/s", "Times", "Command"], rows)


def pass_table(m):
    rows = []
    for t in THREADS:
        row = [t]
        for mode in ("read", "write"):
            for size in (KIB, MIB):
                row.append(m.get("dram-%s-%d-t%s" % (mode, size, t)).gb_text())
        nt = m.cells.get("dram-write-nt-%d-t%s" % (MIB, t))
        row.append(nt.gb_text() if nt else "-")
        rows.append(row)
    cache = []
    for mode in ("read", "write"):
        for t in ("1", "32"):
            c = m.get("cache-%s-1024-t%s" % (mode, t))
            cache.append("%s, %s thread%s: %s GB/s" % (mode, t, "" if t == "1" else "s", c.gb_text()))
    return ["**A pass that only reads, and one that only writes** (`raw_mem read` sums 64-bit words, `raw_mem write` is `memset`; GB/s of bytes read or written, so a write that reads its line "
            "first moves twice that on the bus; the last column stores around the cache, so it does not):", ""] + table(
        ["Threads", "read, 1 KiB blocks", "read, 1 MiB", "write, 1 KiB", "write, 1 MiB", "write around the cache, 1 MiB"], rows) + \
           ["The same in cache (128 KiB pools, 1 KiB blocks): %s." % "; ".join(cache), ""]


def scaling_table(m):
    read, _ = m.read_limit()
    rows = []
    for t in THREADS:
        c, r = m.copy(KIB, t), m.get("dram-read-1024-t%s" % t)
        rows.append([t, c.gb_text(), "%.1f" % (c.median / int(t)), "%.1f / %.1f" % (c.median * COPY_TRAFFIC, c.median * COPY_TRAFFIC_WA), span(c.median, read), r.gb_text()])
    return ["**What one core gets, and how that falls as cores are added** (1 KiB blocks; the efficiency cores and the second hardware threads are slower cores or half a core, so the per-thread "
            "figure falls with them as well as with the bus). **Of the read limit**: the copy's bus traffic over the most a pass that only reads got; the last column is such a pass at 1 KiB:", ""] + table(
        ["Threads", "GB/s copied", "A thread's share, GB/s", "Bus GB/s: x2 / x3", "Of the read limit: x2..x3", "A pass that only reads, GB/s"], rows)


def limit_table(m):
    base = m.copy(KIB, "1")
    rows = []

    def add(what, key):
        c = m.cells[key]
        rows.append([what, c.rate_text(), c.gb_text(), "%+.0f %%" % (100 * (c.median / base.median - 1)) if c is not base else "-", "`%s`" % c.command])
    add("`memcpy`, blocks in order, pools of 256 MiB (the cell the others are read against)", "dram-copy-1024-t1")
    add("blocks in a fixed random order (the prefetcher does not see the next block)", "limit-random-t1")
    for n in (2, 8, 32):
        add("the lines of the block %d ahead fetched by software" % n, "limit-ahead%d-t1" % n)
    add("`rep movsb`", "limit-movsb-t1")
    add("a loop of 32-byte vector moves", "limit-avx2-t1")
    add("stores around the cache (16-byte non-temporal), no read of the destination line", "limit-nt-t1")
    huge = m.get("limit-huge-t1")
    add("pools in transparent huge pages (%.0f of 512 MiB were)" % (huge.huge_kb / 1024), "limit-huge-t1")
    add("pools of 8 MiB: 16 MiB in the L3", "limit-l3-t1")
    add("pools of 128 KiB: in the L2", "cache-copy-1024-t1")
    add("1 MiB blocks (one `memcpy` of 1 MiB)", "dram-copy-1048576-t1")
    add("64 B blocks", "dram-copy-64-t1")
    add("only reading (a pass, GB/s read)", "dram-read-1024-t1")
    add("only writing (`memset`, GB/s written)", "dram-write-1024-t1")
    out = ["**What limits one thread at 1 KiB: the same copy, one change at a time** (one thread on CPU 2):", ""] + table(
        ["What changes", "Copies a second", "GB/s", "Against the first row", "Command"], rows)
    many = []
    for what, key in (("`memcpy` (as in the table above)", "dram-copy-1024-t%s"), ("stores around the cache", "limit-nt-t%s"), ("pools in huge pages", "limit-huge-t%s"),
                      ("the block 8 ahead fetched", "limit-ahead8-t%s")):
        cells = [m.cells.get(key % t) for t in ("1", "8", "32")]
        many.append([what] + [c.gb_text() if c else "-" for c in cells])
    out += ["**The same with 8 and with 32 threads** (GB/s copied):", ""] + table(["What changes", "1 thread", "8 threads", "32 threads"], many)
    return out


def line_table(m):
    read, _ = m.read_limit()
    one_mem, one_cache = m.copy(KIB, "1").median, m.get("cache-copy-1024-t1").median
    best = m.best_copy().median
    per_copy = LINE * KIB / 1e9
    rows = []
    for what, copies, on_thread in (("the kernel's two copies (send, receive), the application reading nothing", 2, 1),
                                    ("the kernel's two copies and one delivery copy by the library", 3, 2)):
        gb = per_copy * copies
        rows.append([what, str(copies), "%.1f" % gb, "%.1f / %.1f" % (gb * COPY_TRAFFIC, gb * COPY_TRAFFIC_WA), span(gb, peak() / 1e9), span(gb, read), share(gb, best),
                     "%d: %.1f GB/s" % (on_thread, per_copy * on_thread), "%s / %s" % (share(per_copy * on_thread, one_mem), share(per_copy * on_thread, one_cache))])
    return ["**What 6 M messages a second of 1 KiB ask of the memory**, if every copy went to the memory (the kernel's packet buffers and the library's slots are reused and mostly stay in cache, "
            "so this is an upper bound; `tools/results/memory_bound.py` makes the same count). **The busiest thread** is the receiving one: the kernel's copy into the library's buffer, and the "
            "delivery copy where there is one; its GB/s of copies is read against one thread's copy through memory (%.1f GB/s) and in cache (%.1f GB/s), both of 1 KiB blocks in this take." % (
                one_mem, one_cache), ""] + table(
        ["Path", "Copies a message", "GB/s copied at 6 M", "Bus GB/s: x2 / x3", "Of the peak: x2..x3", "Of the read limit: x2..x3", "Of the most the memory copied",
         "Copies on the busiest thread: GB/s", "Of one thread's copy through memory / in cache"], rows)


def pct_change(a, b):
    return 100 * (a / b - 1)


def section(doc, row1):
    m = Memory(doc)
    read, rcell = m.read_limit()
    write, wcell = m.write_limit()
    best, one, every = m.best_copy(), m.copy(KIB, "1"), m.copy(KIB, "32")
    big = [m.copy(s, "1").median for s in (4096, 65536, MIB)]
    peak_gb = peak() / 1e9
    out = ["## The memory at 1 KiB and above", "",
           "What the host's memory gives to a copy, by one thread and by all of them, so that the row 1 of the ladder (one copy of 1 KiB by one thread) is read against what the memory can do and not against "
           "the model of a datagram's path. **Orientation only.** Taken by `%s` (the cells and their placement: `tools/bench/ladder_memory.py`; every run with its command, its host "
           "state and the pages that were huge pages: [`memory.json`](../ladder/memory.json)); one cell by hand: `raw_mem copy --size 1024 --pool 256MiB --threads 1 "
           "--cpus 2 --duration 2s --warmup 0.5s`." % TAKE_COMMAND, "", settings_text(doc), "",
           "**The result.** The most any cell copied is **%.1f GB/s** (`%s`): %.1f M copies a second of %s, or %s of the %.1f GB/s peak as bus traffic (%s with write-allocate). A pass "
           "that only reads got %.1f GB/s (%s of the peak) and one that only writes %.1f GB/s. **One thread copies 1 KiB at %.1f GB/s, %s copies a second**, and 4 KiB, 64 KiB and 1 MiB "
           "blocks at %.1f..%.1f GB/s; **all %s hardware threads together copy 1 KiB at %.1f GB/s, %s copies a second**. One core gets %s of the most the memory copied. From 8 threads up the copy of 1 KiB "
           "does not rise: %.1f GB/s with 8, %.1f with 16, %.1f with 24 and %.1f with 32." % (
               best.median, best.command.split(" --cpus")[0], best.median * 1e9 / best.size / 1e6, SIZE_NAMES[best.size], span(best.median, peak_gb), peak_gb, "%.0f %%" % (100 * best.median * COPY_TRAFFIC_WA / peak_gb),
               read, share(read, peak_gb), write, one.median, one.rate_text().split(" ")[0] + " M", min(big), max(big), every.threads, every.median, every.rate_text().split(" ")[0] + " M",
               share(one.median, best.median), m.copy(KIB, "8").median, m.copy(KIB, "16").median, m.copy(KIB, "24").median, every.median), ""]
    out += headline(m, row1)
    out += copy_tables(m)
    out += ["Re-take: `%s`; one cell: its command in the tables above or in `memory.json`." % TAKE_COMMAND, ""]
    out += scaling_table(m)
    out += cache_table(m)
    out += pass_table(m)
    out += limit_table(m)
    g = lambda key: m.get(key).median
    model = mb.rate(KIB, mb.CONSUME_ONLY_TRAFFIC)
    out += ["**Reading.** *What limits one thread* is not the block (4 KiB to 1 MiB give the same rate as 1 KiB), not the translation of addresses (huge pages: %+.0f %%), not the start of each "
            "block for the prefetcher (the lines of the next block fetched by software: %+.0f %% for 2 blocks ahead, %+.0f %% for 8, %+.0f %% for 32), not the instructions (`rep movsb` %+.0f %%, "
            "vector moves %+.0f %%) and not the bus: one thread's copy puts %s of the read limit on it, while a pass that only reads gets %.1f GB/s from one core and %.1f GB/s from 4, and "
            "8 cores copy %.1f times what one does. Two things do move it: stores that skip the read of the destination line (+%.0f %%: they move a third less over the bus), and what the data "
            "is in: a pool in the L3 gives %.1f GB/s and one in the L2 %.1f GB/s, against %.1f GB/s through memory; a random order of the blocks, which the prefetcher cannot follow, loses "
            "%.0f %%. What is left is how much a core keeps in flight to the memory at its latency. That is a conclusion by elimination: the latency and the number of lines in flight "
            "were not measured here." % (
                pct_change(g("limit-huge-t1"), one.median), pct_change(g("limit-ahead2-t1"), one.median), pct_change(g("limit-ahead8-t1"), one.median), pct_change(g("limit-ahead32-t1"), one.median),
                pct_change(g("limit-movsb-t1"), one.median), pct_change(g("limit-avx2-t1"), one.median), span(one.median, read), g("dram-read-1024-t1"), g("dram-read-1024-t4"),
                m.copy(KIB, "8").median / one.median, pct_change(g("limit-nt-t1"), one.median), g("limit-l3-t1"), g("cache-copy-1024-t1"), one.median, -pct_change(g("limit-random-t1"), one.median)), "",
            "**Of the model.** The ceiling of %s a second at 1 KiB in `tools/results/memory_bound.py` is for a datagram, which the kernel copies twice, at 4 bytes of bus traffic a byte of payload and "
            "all of the bus; the row 1 is **one** copy by **one** core. Read against it (%s), it compares a core with the bus. The like comparison is the traffic of the copies against the "
            "peak: the row 1's %.1f GB/s of copying is %s of the %.1f GB/s peak, and %s of what all the cores together copied. The rows of the memory in the tables of 64 B and 4096 B say it so." % (
                millions(model), ratio(row1.rate, model) if row1 is not None and row1.rate else "-", g("dram-copy-1024-t1"), span(g("dram-copy-1024-t1"), peak_gb), peak_gb,
                share(g("dram-copy-1024-t1"), best.median)), ""]
    out += line_table(m)
    problems = failed_claims(doc)
    if problems:
        out += ["**Claims the take does not support** (the reading above is not to be trusted until they are looked at): %s." % "; ".join(problems), ""]
    return out
