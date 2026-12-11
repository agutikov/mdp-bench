#!/usr/bin/env python3
"""headline.py: results/0.0.1/headline.md, the quick set before and after the data path was optimized, with what the rates are of
the reference lines, what the statistics histograms cost and the memory of a run; and README.md beside it, the index.

    tools/results/headline.py            rewrites the page from the committed takes
    tools/results/headline.py --check    fails when the page is not what they give
    tools/results/headline.py --print    prints it
"""
import json
import sys
import tomllib

import takes as tk
from takes import ROOT, amount, change, table

import memory_bound as mb  # noqa: E402

PAGE = ROOT / "results/0.0.1/headline.md"
# (point, take of the fractions, reference line a second, what the line is)
LINES = (("oneway-4k", "4k", mb.rate(4096, mb.TRAFFIC_PER_PAYLOAD_BYTE), "4 KiB, payload written and read"),
         ("rr-1024", "4k", mb.rate(4096, mb.TRAFFIC_PER_PAYLOAD_BYTE) / 2, "4 KiB requests, payload written and read"),
         ("oneway-4k-consume", "4k-consume", mb.rate(4096, mb.CONSUME_ONLY_TRAFFIC), "4 KiB, payload not touched"),
         ("rr-1024-consume", "4k-consume", mb.rate(4096, mb.CONSUME_ONLY_TRAFFIC) / 2, "4 KiB requests, payload not touched"),
         ("oneway-1k", "1k", mb.LINE, "1 KiB"),
         ("oneway-1k-consume", "1k", mb.LINE, "1 KiB"),
         ("oneway-1k-batch-consume", "1k", mb.LINE, "1 KiB"))


def whats():
    out = {}
    for name in ("quick.toml", "quick_1k.toml"):
        with open(ROOT / "tools/bench" / name, "rb") as f:
            out.update({p["id"]: p["what"] for p in tomllib.load(f)["point"]})
    return out


def quick_row(point, q, what, label=None):
    r = q.rate(point)
    gb = (point, "messages_per_s") not in q.rows
    value = (lambda v: "%.2f GB/s" % v) if gb else amount
    cpu = q.rows.get((point, "cpu_ns_per_unit"))
    p99 = q.rows.get((point, "rtt_p99_us"))
    return ["`%s`" % (label or point), what, value(r["a"]), value(r["b"]), change(r["a"], r["b"]), r["judgement"].replace(" beyond", ", beyond").replace(",,", ","),
            "%s / %s" % (amount(cpu["a"]), amount(cpu["b"])) if cpu else "-", "%s / %s" % (amount(p99["a"]), amount(p99["b"])) if p99 else "-"]


def chain_row(point, take, what):
    metric = take.rate_metric(point)
    a, b = take.median("unoptimized", point, metric), take.median("optimized", point, metric)
    value = (lambda v: "%.2f GB/s" % v) if metric == "payload_gbytes_per_s" else amount
    got = take.compare("unoptimized", "optimized", point, metric)
    both = lambda m: " / ".join(amount(take.median(s, point, m)) if take.median(s, point, m) is not None else "-" for s in ("unoptimized", "optimized"))  # noqa: E731
    rounds = [len(take.values(s, point, metric)) for s in ("unoptimized", "optimized")]
    note = "" if rounds == [6, 6] else " (rounds counted: %d / %d)" % tuple(rounds)
    return ["`%s`" % point, what + note, "-" if a is None else value(a), value(b), "-" if a is None else change(a, b), got[1] if got else "no such calls before",
            both("cpu_ns_per_unit"), both("rtt_p99_us") if take.median("optimized", point, "rtt_p99_us") is not None else "-"]


HEAD = ["Point", "What", "Before", "After", "Change", "Judged", "CPU ns a unit, before / after", "p99 us, before / after"]


PROFILES = (("oneway_1k_batch_consume_window4096", "one way 1 KiB through the batch calls, payload not touched, 4096 open"),
            ("oneway_1k", "one way 1 KiB, payload written and checked, 1024 open"),
            ("oneway_4k_consume", "one way 4 KiB, payload not touched, 1024 open"),
            ("oneway_senders16", "one way 1 KiB, 16 senders to one receiver"),
            ("reqresp_open64", "4 KiB request/response, 64 open"),
            ("reqresp_open1024", "4 KiB request/response, 1024 open"),
            ("reqresp_open1024_consume", "4 KiB request/response, 1024 open, payload not touched"),
            ("loss_reqresp_1pct", "4 KiB request/response, 64 open, 1 % loss"),
            ("bulk_1mib_4k_bound7", "one way 1 MiB in 4 KiB blocks, room for 7 messages in reassembly"))


def profile_rows():
    rows = []
    for job, what in PROFILES:
        with open(ROOT / "results/profiles" / (job + ".assembled") / "profile.json", encoding="utf8") as f:
            doc = json.load(f)
        threads = doc["threads_record_window"]
        cell = lambda x: "%.2f (%.2f + %.2f)" % (x["busy"], x["user"], x["system"])  # noqa: E731
        engine = {x["process"]: x for x in threads if x["thread"] == "mdp-engine"}
        app = max((x for x in threads if x["thread"] != "mdp-engine"), key=lambda x: x["busy"])
        rows.append(["[`%s`](../profiles/%s.assembled/summary.txt)" % (job, job), what, amount(doc["window_rates"]["record"]),
                     cell(engine["req"]) if "req" in engine else "-", cell(engine["resp"]), "`%s` of the %s: %s" % (
                         app["thread"], {"req": "sender", "resp": "receiver"}[app["process"]], cell(app))])
    return rows


def render():
    what = whats()
    four = tk.Quick("4k", "unoptimized")
    again = tk.Quick("4k-bulk-again", "unoptimized")
    consume = tk.Quick("4k-consume", "unoptimized-consume")
    one = tk.chain("headline-1k")
    hist = tk.chain("histograms")
    line = tk.chain("line")
    rec = tk.builds.recorded_builds()
    out = ["# Before and after the data path was optimized: the quick set", "",
           "Generated by `tools/results/headline.py` from the committed takes; `--check` holds the page. **Orientation only**: windows of seconds "
           "([quick-set.md](../../docs/quick-set.md)), processes over the loopback on one laptop, six interleaved rounds, medians. **Before**: mdp `%s`; "
           "**after**: mdp `%s`, the build of this version ([the index](README.md)). A unit is a message (one way) or a request with its answer. "
           "The points, with their CPUs and settings, are those of [`quick.toml`](../../tools/bench/quick.toml) and [`quick_1k.toml`](../../tools/bench/quick_1k.toml). Both statistics histograms are on in every run of the quick set (the library's "
           "default is off), which costs the optimized library at 1 KiB: see below." % (rec["unoptimized"]["mdp"][:12], rec["optimized"]["mdp"][:12]), "",
           "## 4 KiB (and 16 KiB, 1 MiB)", "",
           "Takes: [`quick-set/4k`](../cumulative/quick-set/4k/quick.md), [`4k-bulk-again`](../cumulative/quick-set/4k-bulk-again/quick.md), "
           "[`4k-consume`](../cumulative/quick-set/4k-consume/quick.md) (every metric with its pair ratios and thresholds).", ""]
    rows = []
    for p in four.points:
        if p == "bulk-1m":
            rows.append(quick_row(p, again, what[p] + " (taken again alone)"))
            rows.append(quick_row(p, four, what[p] + " (first take)", "bulk-1m"))
        else:
            rows.append(quick_row(p, four, what[p]))
    rows += [quick_row(p, consume, what[p]) for p in consume.points]
    out += table(HEAD, rows)
    first = four.rate("bulk-1m")
    out += ["`bulk-1m` read %+.0f %% in the first take and %+.0f %% alone: large messages on this host fall now and then into a slow mode, with datagrams "
            "sent again on a loopback that loses nothing. Both takes are kept." % (first["delta"], again.rate("bulk-1m")["delta"]), "",
            "## 1 KiB", "", "Take: [`headline-1k.json`](../cumulative/headline-1k.json).", ""]
    out += table(HEAD, [chain_row(p, one, what[p]) for p in one.points])
    out += ["## Against the reference lines", "",
            "The lines are the memory-bus ceilings of a model and the 6 M messages of 1 KiB a second of [memory-ceiling.md](memory-ceiling.md): "
            "yardsticks, not measured limits, and none is reached.", ""]
    rows = []
    for point, which, ref, text in LINES:
        if which == "1k":
            metric = one.rate_metric(point)
            a, b = one.median("unoptimized", point, metric), one.median("optimized", point, metric)
        else:
            r = (four if which == "4k" else consume).rate(point)
            a, b = r["a"], r["b"]
        share = lambda v: "-" if v is None else ("%.0f %%" % (100 * v / ref) if v / ref >= 0.2 else "%.1f %%" % (100 * v / ref))  # noqa: E731
        rows.append(["`%s`" % point, "%.2f M (%s)" % (ref / 1e6, text), share(a), share(b)])
    out += table(["Point", "Line, a second", "Before", "After"], rows)
    out += ["## The statistics histograms", "",
            "`latency_histograms` and `recovery_histograms` are off by default; the quick set switches them on. The same build with and without, "
            "[`histograms.json`](../cumulative/histograms.json):", ""]
    rows = []
    for p in hist.points:
        metric = hist.rate_metric(p)
        on, off = hist.median("optimized", p, metric), hist.median("no-histograms", p, metric)
        rows.append(["`%s`" % p, amount(on), amount(off), "%+.0f %%" % (100 * (off / on - 1)),
                     "%s / %s" % tuple(amount(hist.median(s, p, "cpu_ns_per_unit")) for s in ("optimized", "no-histograms"))])
    out += table(["Point", "Histograms on, a second", "Off", "Off over on", "CPU ns a unit, on / off"], rows)
    out += ["## Which thread is busy", "",
            "Profiles of the optimized build (`tools/profile/profile.py run JOB`, jobs of `tools/profile/`; the files do not record the commit). "
            "CPUs a thread used while it was recorded (user + system); `perf` saw user space only on this host. The rate is data datagrams sent a second by all processes "
            "(a message of one block is one datagram; request/response counts both directions). A thread of the application that waits by polling is busy without being the bound.", ""]
    out += table(["Job", "Point", "Data datagrams a second", "Engine, requesting or sending side", "Engine, answering or receiving side", "Busiest other thread"], profile_rows())
    out += ["Only at one way 1 KiB is an engine a full CPU or near it. Where the peer writes and checks the payload, its own threads are full first. "
            "With 64 to 1024 requests open no engine is full: the rate is the round trip, the wake-ups and what the engine gathers before a send.", ""]
    out += ["## Memory of a run", "",
            "Peak resident memory of all processes of a run together, GiB, from [`line.json`](../cumulative/line.json) (3 rounds). The optimized "
            "library takes and writes its whole `memory_limit` (1 GiB by default) when a context is made: a pair of processes holds two. The 16-sender "
            "points size `memory_limit` of each of their processes to its peers (`auto` of the sweep); `mixed` runs its three processes at 2 GiB each.", ""]
    rows = []
    for p in line.points:
        a, b = line.median("unoptimized", p, "rss_peak_bytes"), line.median("optimized", p, "rss_peak_bytes")
        if b is not None:
            rows.append(["`%s`" % p, what[p], "-" if a is None else "%.2f" % (a / 2**30), "%.2f" % (b / 2**30)])
    out += table(["Point", "What", "Before", "After"], rows)
    out += ["## Runs left out", ""]
    rows = []
    for name, q in (("4k", four), ("4k-bulk-again", again), ("4k-consume", consume)):
        rows += [[name, "`%s`" % r[0], {"a": "before", "b": "after"}[r[1]], r[2], r[3]] for r in q.left_out]
    for r in one.doc["runs"]:
        if not r["counted"]:
            rows.append(["headline-1k", "`%s`" % r["point"], {"unoptimized": "before", "optimized": "after"}[r["side"]], str(r["round"]), "; ".join(r.get("reasons", []))])
    out += table(["Take", "Point", "Side", "Round", "Why"], rows) if rows else ["None.", ""]
    out += ["## Taking it again", "",
            "On mains power, profile and governor `performance`, nothing else running; the builds are made by `tools/builds.py make NAME --mdp REV --bench REV` "
            "with the commits of [`tools/builds.toml`](../../tools/builds.toml), and `./run_benchmarks.sh quick BEFORE AFTER --rounds 6` takes the 4 KiB set; "
            "the commands as they were run are in each take's file.", ""]
    return "\n".join(out).rstrip() + "\n"


def index():
    """results/0.0.1/README.md."""
    line = tk.chain("line")
    rec = tk.builds.recorded_builds()
    med = line.median
    mixed = lambda side: "%s requests a second, p99 %.2g ms" % (amount(med(side, "mixed", "messages_per_s")), med(side, "mixed", "rtt_p99_us") / 1000)  # noqa: E731
    cpu = lambda side: amount(med(side, "rr-1", "cpu_ns_per_unit"))  # noqa: E731
    out = ["# Measurements of version 0.0.1", "",
           "Generated by `tools/results/headline.py`; `--check` holds the page.", "",
           "**Orientation only.** One laptop (i9-14900HX, Linux 7.3, mains power, platform profile and governor `performance`, a desktop session running), "
           "processes over the loopback, windows of seconds, socket buffers capped by the host at 4 MiB (`net.core.rmem_max`). Nothing was measured over "
           "a network. **The full benchmark suite ([the specification](../../docs/specification.md)) was never run on this version**: these numbers show "
           "what changed and roughly where the library stands, and are not results to quote as its performance.", "",
           "## What was measured", ""]
    out += table(["Build", "mdp", "this repository", "What it is"],
                 [["measured", "`%s`" % rec["optimized"]["mdp"], "`%s`" % rec["optimized"]["bench"], "the library of version 0.0.1 as it was measured"],
                  ["before", "`%s`" % rec["unoptimized"]["mdp"], "`%s`" % rec["unoptimized"]["bench"], "the library before its data path was optimized, with the peer of its time"],
                  ["before, consume-only points", "`%s`" % rec["unoptimized-consume"]["mdp"], "`%s` + patch" % rec["unoptimized-consume"]["bench"],
                   "the same, its peer given `--consume-only` ([`builds.toml`](../../tools/builds.toml))"]])
    out += ["Version 0.0.1 holds one change of code after the measured commit: `stop()` waits until every peer has been sent its closing notice "
            "(`git -C ../mdp diff %s v0.0.1 -- src include`, from the root of this repository). It acts only while a context closes; the version was not "
            "measured again with it." % rec["optimized"]["mdp"][:12], "",
            "Settings that these pages name and the library no longer has were removed after version 0.0.1.", "",
            "## Pages", ""]
    out += table(["Page", "What it answers"],
                 [["[headline.md](headline.md)", "the quick set before and after, 4 KiB and 1 KiB; shares of the reference lines; histograms; busy threads; memory"],
                  ["[ladder.md](ladder.md)", "from `memcpy` and raw sockets up to the library and its examples; the library against framed TCP, SCTP and raw UDP"],
                  ["[optimizations.md](optimizations.md)", "every change of the data path considered, applied or not, and what each did"],
                  ["[memory-ceiling.md](memory-ceiling.md)", "the ceiling the memory bus puts on the rate by arithmetic, and the reference lines"]])
    out += ["## What got worse", "",
            "The rate was bought with memory, CPU and in places latency. From [`line.json`](../cumulative/line.json) (3 rounds; the builds are those "
            "of [optimizations.md](optimizations.md)):", "",
            "* **Memory.** A context takes and writes its whole `memory_limit` (1 GiB by default) when it is made: a pair of processes peaks at %.1f GiB "
            "resident at `rr-64` where the build before took %.2f GiB." % (med("optimized", "rr-64", "rss_peak_bytes") / 2**30, med("unoptimized", "rr-64", "rss_peak_bytes") / 2**30),
            "* **`mixed`** (4 KiB requests beside a 64 MiB transfer) is far below a build in the middle of the work: %s with `receive-coalescing` "
            "(`send-2`), %s at the end (before: %s). Its spread is wide, and much of its p99 is the peer's own verification of 64 MiB." % (
                mixed("send-2"), mixed("optimized"), mixed("unoptimized")),
            "* **`rr-64`**: %s requests a second at `datapath-1`, %s from `batch-calls` on: more datagrams a peer in a round "
            "(`max_data_datagrams_per_peer`) help the one-way rate and cost this point." % (
                amount(med("datapath-1", "rr-64", "messages_per_s")), amount(med("optimized", "rr-64", "messages_per_s"))),
            "* **CPU at one request open** rose when one engine thread that spins before it sleeps replaced two that slept: %s ns a request at "
            "`pacing-1`, %s at `engine-1`, %s at the end (before: %s)." % (cpu("pacing-1"), cpu("engine-1"), cpu("optimized"), cpu("unoptimized")),
            "* **Periodic loss**: with every hundredth datagram dropped on purpose `mdp_calls` ran clearly slower with the final `receive_gather_pause` "
            "than without it; random drops showed no difference. No take of this is committed.",
            "* **Behaviour**: what does not fit the memory of a context is refused (`message_too_large`, `queue_full`, an address above `max_peers`), "
            "and confirmations are held for what the application has not taken (the library's `docs/specification.md`).", "",
            "## Where it stands against others", "",
            "Framed TCP is ahead of the library's best row at every size where the application does not touch the payload, and the two are level from "
            "64 KiB where it writes and reads every byte; raw UDP, which neither confirms nor retransmits, is ahead; SCTP is behind "
            "([ladder.md](ladder.md), \"The library against the competitors\").", "",
            "## The data", "",
            "| Folder | What is in it |", "| --- | --- |",
            "| [`../cumulative/`](../cumulative/) | the takes behind these pages: the line of builds, the switches turned off, 1 KiB, histograms, the 4 KiB quick set |",
            "| [`../ladder/`](../ladder/) | the ladder, the competitors, the audit of the raw programs' techniques |",
            "| [`../profiles/`](../profiles/) | profiles and flame graphs; `*.assembled` are of the measured build, the others of earlier ones |",
            "| [`../send-side/`](../send-side/) | long messages with and without send segmentation and receive coalescing |",
            "| [`../build-pair/`](../build-pair/) | the A/B take of each change when it was made, builds of the time |",
            "| [`../README.md`](../README.md) | the report of the sweeps of a much earlier build (the baseline), for the shape of its curves only |", ""]
    return "\n".join(out).rstrip() + "\n"


def main(argv):
    pages = {PAGE: render(), PAGE.parent / "README.md": index()}
    if "--print" in argv:
        sys.stdout.write("".join(pages.values()))
    elif "--check" in argv:
        stale = [str(p) for p, text in pages.items() if not p.exists() or p.read_text() != text]
        if stale:
            print("headline: %s is not what tools/results/headline.py gives; run it without --check" % ", ".join(stale), file=sys.stderr)
            return 1
        print("headline: ok")
    else:
        for p, text in pages.items():
            p.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
