#!/usr/bin/env python3
"""performance_page.py: docs/performance.md of the library, the short summary of what was measured, for its users.

    tools/results/performance_page.py            writes the page into the library's source tree (tools/mdp_tree.py says where)
    tools/results/performance_page.py --check    fails when the library's page is not what the committed takes give
    tools/results/performance_page.py --print    prints it

The page belongs to the library, so it names nothing of this repository: no program, file or link of it. Every figure comes from
a committed take; the prose says what the figures say, and the sentences that claim who is ahead are checked against them (a take
that stops saying so ends the generator with an error).
"""
import json
import sys
from pathlib import Path

import takes as tk
from takes import ROOT, amount, table

import competitors_page as cp  # noqa: E402
import mdp_tree  # noqa: E402

TAKE = ROOT / "results/ladder/competitors.json"
SIZES = ((1024, "1 KiB", "1 KiB", 4096), (4096, "4 KiB", "4 KiB", 1024), (65536, "64 KiB", "8 KiB", 64), (1 << 20, "1 MiB", "8 KiB", 8))


class Claim(Exception):
    pass


def need(cond, what):
    if not cond:
        raise Claim("the takes no longer say: " + what)


def rows_of(doc, size):
    """The best median row of each kind at `size`, for both forms of the application's work."""
    cases = cp.by_size(doc, size)
    rate = lambda c: cp.cell(c, "rate")  # noqa: E731

    def best(group, form):
        found = [c for c in cases if c["group"] == group and form(c) and "as it was" not in c["label"]]
        need(found, "a row of %s at %d bytes" % (group, size))
        return max(found, key=rate)
    return {(group, name): best(group, form) for group in ("mdp", "tcp", "udp", "sctp") for name, form in (("untouched", cp.is_consume), ("checked", cp.is_verified))}


def with_loss(c):
    lost = cp.cell(c, "loss_percent") or 0.0
    return amount(cp.cell(c, "rate")) + (" (%.0f %% lost)" % lost if lost >= 1 else "")


def render():
    doc = json.loads(TAKE.read_text())
    optimized = tk.builds.recorded_builds()["optimized"]["mdp"]
    need(doc["revisions"]["mdp"][:40] == optimized, "the comparison is of the measured commit")
    four = tk.Quick("4k", "unoptimized")
    one = tk.chain("headline-1k")
    line = tk.chain("line")
    hist = tk.chain("histograms")
    rows = {size: rows_of(doc, size) for size, _, _, _ in SIZES}
    rate = lambda c: cp.cell(c, "rate")  # noqa: E731
    share = {(size, form): 100 * rate(rows[size][("mdp", form)]) / rate(rows[size][("tcp", form)]) for size, _, _, _ in SIZES for form in ("untouched", "checked")}
    need(all(share[(s, "untouched")] < 90 for s, _, _, _ in SIZES), "framed TCP is ahead at every size when the payload is not touched")
    need(90 <= share[(4096, "checked")] < 97, "within a tenth of TCP at 4 KiB when every byte is written and checked")
    need(all(share[(s, "checked")] >= 97 for s in (65536, 1 << 20)), "level with TCP from 64 KiB when every byte is written and checked")
    need(share[(1024, "checked")] < 90, "behind TCP at 1 KiB when every byte is written and checked")
    need(all(rate(rows[s][("udp", "untouched")]) > rate(rows[s][("mdp", "untouched")]) for s, _, _, _ in SIZES), "raw UDP is ahead when the payload is not touched")
    need(all(rate(rows[s][("sctp", f)]) < rate(rows[s][("mdp", f)]) for s, _, _, _ in SIZES for f in ("untouched", "checked")), "SCTP is behind at every size")

    out = ["# Performance", "",
           "**Orientation, not a specification.** One laptop (Intel i9-14900HX, Linux 7.3, mains power, `performance` governor, a desktop session "
           "running), processes talking over the loopback interface, runs of a few seconds, medians of 3 to 6 rounds. The host capped socket buffers "
           "at 4 MiB. Checksum off. Measured at commit `%s`. Of the code changed since, `stop()` waits for its closing notices, which acts only while a context closes, and settings that were alternatives to the measured defaults are removed; the figures were not taken again. "
           "Expect other figures on another machine, and very likely another picture over a network." % optimized[:12], "",
           "## One way, one sender and one receiver", "",
           "Messages a second between two processes. The comparison programs are written for this measurement, one thread a side: **TCP** with a "
           "length before every message and **UDP** with `sendmmsg`, segmentation offload and receive coalescing, which neither confirms nor "
           "retransmits, both tuned; **SCTP** with bundling and 4 MiB buffers. MDP is its fastest of the single-message calls, the batch calls and "
           "a benchmark program, at the default configuration except the block size. MDP had 4 CPUs for the pair, as it runs a thread of its own "
           "beside the application's on each side; the other programs had 2.", "",
           "**The application neither writes nor reads the payload** (what the transport itself costs):", ""]
    out += table(["Message", "Block size, messages open", "MDP", "TCP", "UDP, unreliable", "SCTP", "MDP of TCP"],
                 [[name, "%s, %d" % (block, window), amount(rate(rows[s][("mdp", "untouched")])), amount(rate(rows[s][("tcp", "untouched")])),
                   with_loss(rows[s][("udp", "untouched")]), amount(rate(rows[s][("sctp", "untouched")])), "%.0f %%" % share[(s, "untouched")]]
                  for s, name, block, window in SIZES])
    out += ["**The application writes and checks every byte** (a checksum of the application's own on both ends, which takes most of the time of "
            "a large message):", ""]
    out += table(["Message", "MDP", "TCP", "UDP, unreliable", "SCTP", "MDP of TCP"],
                 [[name, amount(rate(rows[s][("mdp", "checked")])), amount(rate(rows[s][("tcp", "checked")])), with_loss(rows[s][("udp", "checked")]),
                   amount(rate(rows[s][("sctp", "checked")])), "%.0f %%" % share[(s, "checked")]] for s, name, _, _ in SIZES])
    single, batch = (next(c for c in cp.by_size(doc, 1024) if c["key"] == "mdp-calls-%s-1024" % k) for k in ("sendrecv", "batch"))
    out += ["At 1 KiB `send()` with `receive()` moved %s messages a second at %.0f ns of CPU a message (both sides), the batch calls %s at %.0f ns; "
            "TCP used %.0f ns." % (amount(rate(single)), cp.cpu_ns(single), amount(rate(batch)), cp.cpu_ns(batch), cp.cpu_ns(rows[1024][("tcp", "untouched")])), "",
            "## Requests and answers", "",
            "A request and an answer of the same size, a message of one datagram, many open at once; the payload written and checked by the "
            "application, both latency and recovery histograms on. Requests a second and the 99th percentile of the round trip.", ""]
    body = []
    for label, p4, p1 in (("1", "rr-1", "rr-1-1k"), ("64", "rr-64", "rr-64-1k"), ("1024", "rr-1024", "rr-1024-1k"), ("64, 1 % of datagrams lost", "loss-1", "loss-1-1k")):
        body.append([label, amount(four.rows[(p4, "messages_per_s")]["b"]), "%s us" % amount(four.rows[(p4, "rtt_p99_us")]["b"]),
                     amount(one.median("optimized", p1, "messages_per_s")), "%s us" % amount(one.median("optimized", p1, "rtt_p99_us"))])
    out += table(["Requests open", "4 KiB (4 KiB blocks)", "p99", "1 KiB (1 KiB blocks)", "p99"], body)
    out += ["A 4 KiB message is one datagram only with `block_size` of 4 KiB or more, which needs a path MTU of 9000 on a real network; the "
            "loopback hides that.", "",
            "## Where MDP is behind", "",
            "* **TCP, in bulk.** TCP hands the kernel a byte stream and moves far more bytes a system call, with no unit of its own above the byte, "
            "and it promises less: bytes are acknowledged, no message has an outcome. MDP reaches %.0f to %.0f %% of it where the application does "
            "not touch the payload. Where it writes and checks every byte it reaches %.0f %% at 1 KiB, %.0f %% at 4 KiB and is level from 64 KiB." % (
                min(share[(s, "untouched")] for s, _, _, _ in SIZES), max(share[(s, "untouched")] for s, _, _, _ in SIZES), share[(1024, "checked")], share[(4096, "checked")]),
            "* **Raw UDP.** The unreliable program is faster where the payload is not touched; at the larger sizes it is also losing datagrams.",
            "* **Memory.** Every context takes and writes its whole `memory_limit` (1 GiB by default) when it is made: two processes that exchange "
            "4 KiB requests were about %.1f GiB resident together. Set the key to what the peers need ([memory.md](memory.md))." % (
                line.median("optimized", "rr-64", "rss_peak_bytes") / 2**30),
            "* **Small requests beside a very large transfer.** 4 KiB requests, 64 open, while the receiver also takes a 64 MiB message: %s requests "
            "a second with a 99th percentile of %.0f ms, against %s and %.1f ms without the transfer. The figure varies widely from run to run." % (
                amount(four.rows[("mixed", "messages_per_s")]["b"]), four.rows[("mixed", "rtt_p99_us")]["b"] / 1000,
                amount(four.rows[("rr-64", "messages_per_s")]["b"]), four.rows[("rr-64", "rtt_p99_us")]["b"] / 1000),
            "* **Large messages are uneven.** At 64 KiB and 1 MiB single runs fell to a fraction of the others, with datagrams sent again although "
            "nothing was dropped on purpose. There is no congestion control ([specification.md](specification.md)).", "",
            "## Two settings that matter", "",
            "* `latency_histograms` and `recovery_histograms` are off by default and cost rate when on: at 1 KiB through the batch calls with an "
            "untouched payload %s messages a second with them, %s without." % (
                amount(hist.median("optimized", "oneway-1k-batch-consume", "messages_per_s")),
                amount(hist.median("no-histograms", "oneway-1k-batch-consume", "messages_per_s"))),
            "* The defaults of how the engine waits and gathers (`engine_idle`, `send_wait`, `receive_gather_pause`) were chosen for throughput over "
            "the loopback; no other value was better at every load measured ([options.md](options.md)).", "",
            "## Not measured", "",
            "* Anything over a network: a real MTU, adapter offloads, a real round trip, loss, reordering or congestion of a link.",
            "* Another CPU, another kernel, a server, more than one host.",
            "* Long runs: no figure here is of more than seconds, so nothing is said about memory or rate over hours.",
            "* More than 16 peers at the rates above, the checksum on, other transports for requests and answers.",
            "* A full, repeated benchmark with confidence bounds: these are short comparisons on a machine in use.", ""]
    return "\n".join(out).rstrip() + "\n"


def main(argv):
    try:
        text = render()
    except Claim as e:
        print("performance_page: %s" % e, file=sys.stderr)
        return 1
    page = Path(mdp_tree.require_source("docs", "performance.md"))
    if "--print" in argv:
        sys.stdout.write(text)
    elif "--check" in argv:
        if not page.exists() or page.read_text() != text:
            print("performance_page: %s is not what tools/results/performance_page.py gives; run it without --check" % page, file=sys.stderr)
            return 1
        print("performance_page: ok")
    else:
        page.write_text(text)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
