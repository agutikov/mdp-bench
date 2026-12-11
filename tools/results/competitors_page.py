"""The competitors section of the ladder page (tools/results/ladder_page.py): the library against framed TCP, raw UDP and SCTP at 1 KiB, 4 KiB, 64 KiB and 1 MiB, one
pair of processes, from the committed take results/ladder/competitors.json (tools/bench/ladder_competitors.py), and what the
tuning of the competitors changed, from the audit files of results/ladder/competitors/audit (tools/bench/ladder_audit_competitors.toml).

Nothing is measured here. Every sentence about who wins is derived from the take and held by `problems` (run by `tools/results/ladder_page.py --check`).
"""
import json
import statistics
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
TAKE = BENCH / "results/ladder/competitors.json"
AUDIT_DIR = BENCH / "results/ladder/competitors/audit"
AUDIT_TABLE = BENCH / "tools/bench/ladder_audit_competitors.toml"
TAKE_COMMAND = "tools/bench/ladder_competitors.py take"
SIZES = (1024, 4096, 65536, 1048576)
SIZE_TEXT = {1024: "1 KiB", 4096: "4 KiB", 65536: "64 KiB", 1048576: "1 MiB"}
LINE = 6e6  # messages of 1 KiB a second between one pair

# What each program gives and does not give: the page says it beside every number, the comparison is orientation only.
GIVES = (
    ("every message delivered, or an outcome says it was not", "yes: once, or an outcome says it was not (a timeout is an unknown outcome)", "yes: the kernel retransmits, or the connection fails", "**no**: a lost datagram is lost; the receiver counts it", "yes: the kernel"),
    ("a message arrives whole", "yes", "a length of our own in the stream", "a header of our own and reassembly", "the transport keeps the boundaries"),
    ("a confirmation of each message to its sender", "yes: an outcome a message", "**no**: the stream's bytes are acknowledged, no message is", "**no**: one report of the count at the end", "**no**: one report at the end"),
    ("order between messages", "none promised", "total: one stream, a lost segment holds back every later message", "none", "per stream"),
    ("flow control", "windows and memory limits of its own", "the kernel's window", "**none**: a faster sender overruns the receiver", "the kernel's window"),
)
GROUP_TEXT = {"mdp": "the library", "tcp": "`tcp_framed`", "udp": "`udp_mmsg`", "sctp": "`sctp_msg`", "raw": "raw ceiling"}


def millions(x):
    if x >= 1e6:
        return "%.2f M" % (x / 1e6)
    return "%.1f k" % (x / 1e3) if x >= 1e3 else "%.0f" % x


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "| " + " | ".join("---" for _ in head) + " |"] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def cell(c, field):
    values = [r[field] for r in c["runs"] if r.get(field) is not None]
    return statistics.median(values) if values else None


def rate_text(c):
    rates = [r["rate"] for r in c["runs"]]
    return "%s (%s..%s)" % (millions(statistics.median(rates)), millions(min(rates)), millions(max(rates)))


def cpu_ns(c):
    """The CPU a message costs both sides, summed; None for a program whose CPU is not taken thread by thread."""
    s, r = cell(c, "send_ns"), cell(c, "recv_ns")
    return None if s is None else s + (r or 0.0)


def is_consume(c):
    return "consum" in c["label"] or c["key"].startswith(("raw-", "mdp-calls")) or ", consume" in c["label"]


def is_verified(c):
    return ", verified" in c["label"] or "writing" in c["label"]


def by_size(doc, size):
    return [c for c in doc["cases"] if c["size"] == size and c["runs"]]


def percent(x):
    return "%.2f %%" % x if x >= 0.005 else ("under 0.01 %" if x > 0 else "0")


def loss_text(c):
    """The median loss of the runs; the worst run beside it where it says more (a run that lost fails the verdicts that count it)."""
    losses = [r["loss_percent"] for r in c["runs"] if r.get("loss_percent") is not None]
    if not losses:
        return "-"
    median, worst = percent(statistics.median(losses)), percent(max(losses))
    return median if median == worst or statistics.median(losses) >= 0.005 else "%s (worst run %s)" % (median, worst)


def kind_text(c):
    """What the run is: the verdicts of the run for a baseline, whether every message arrived once for the library."""
    runs = c["runs"]
    if c["kind"] in ("calls",):
        return "every message once" if all(r.get("all_once") for r in runs) else "**not once**"
    if c["kind"] == "peer":
        return "consume" if "consum" in c["label"] else "payload checked"
    if c["kind"] == "raw":
        return "no payload, no check"
    failed = sorted({f for r in runs for f in r.get("failed", [])})
    form = "payload checked" if is_verified(c) else "consume"
    label = "eligible for a goodput claim" if all(r.get("eligible") for r in runs) else "labelled `wire rate` (not a goodput claim)"
    return "%s; %s%s" % (form, label, ("; " + ", ".join("`%s` failed" % f for f in failed)) if failed else "")


def best(cases, pred, key="rate"):
    rows = [c for c in cases if pred(c)]
    return max(rows, key=lambda c: cell(c, key) or 0.0) if rows else None


def size_section(doc, size):
    cases = by_size(doc, size)
    text = SIZE_TEXT[size]
    out = ["### %s" % text, ""]
    rows = []
    for c in cases:
        rate = cell(c, "rate")
        cpu = cpu_ns(c)
        rows.append(["%s" % GROUP_TEXT[c["group"]], c["label"], rate_text(c), "%.2f" % (rate * size / 1e9), "-" if cpu is None else "%.0f" % cpu,
                     ("%.0f / %.0f" % (cell(c, "send_ns"), cell(c, "recv_ns") or 0)) if cell(c, "send_ns") is not None else "-", loss_text(c), kind_text(c)]
                    + (["%.0f %%" % (100 * rate / LINE)] if size == 1024 else []))
    head = ["Who", "Row", "Messages/s (least..most)", "GB/s", "CPU ns a message, both sides", "sender / receiver", "Loss", "What the run is"] + (["Of 6 M"] if size == 1024 else [])
    out += table(head, rows)
    return out


def verdict_sentences(doc):
    """Who is ahead at each size, in the consume form and in the verified form, from the take."""
    out = []
    for size in SIZES:
        cases = by_size(doc, size)
        mdp_c = best(cases, lambda c: c["group"] == "mdp" and is_consume(c))
        mdp_v = best(cases, lambda c: c["group"] == "mdp" and is_verified(c))
        def competitor(c, form):
            return c["group"] in ("tcp", "udp", "sctp") and form(c) and ("tuned" in c["label"] or c["group"] == "sctp")
        comp_c = best(cases, lambda c: competitor(c, is_consume))
        comp_v = best(cases, lambda c: competitor(c, is_verified))
        if not (mdp_c and comp_c and mdp_v and comp_v):
            continue
        r = lambda c: cell(c, "rate")  # noqa: E731

        def lost(c):
            return " with %s of its datagrams lost" % percent(cell(c, "loss_percent")) if (cell(c, "loss_percent") or 0) > 0 else ""
        out.append("* **%s**: consume form, the best row of the library `%s` %s a second (%.2f GB/s, %.0f ns of CPU a message), the best competitor `%s` %s (%.2f GB/s, %.0f ns)%s: **the library is %.0f %% of it**%s. "
                   "Payload written and checked: the library %s (%s), the best competitor %s (%s)%s: **%.0f %%**." % (
                       SIZE_TEXT[size], mdp_c["key"], millions(r(mdp_c)), r(mdp_c) * size / 1e9, cpu_ns(mdp_c), comp_c["key"], millions(r(comp_c)), r(comp_c) * size / 1e9, cpu_ns(comp_c), lost(comp_c),
                       100 * r(mdp_c) / r(comp_c), (", %.0f %% of the 6 M line against %.0f %% for the competitor" % (100 * r(mdp_c) / LINE, 100 * r(comp_c) / LINE)) if size == 1024 else "",
                       millions(r(mdp_v)), mdp_v["key"], millions(r(comp_v)), comp_v["key"], lost(comp_v), 100 * r(mdp_v) / r(comp_v)))
    return out


def audit_rows():
    """[(entry, {size: doc})] of the table and the files of the audit that were taken."""
    if not AUDIT_TABLE.exists() or not AUDIT_DIR.exists():
        return None
    table_ = tomllib.loads(AUDIT_TABLE.read_text())
    docs = {}
    for f in sorted(AUDIT_DIR.glob("*.json")):
        d = json.loads(f.read_text())
        docs[(d["name"], d["size"])] = d
    return table_, docs


def judge(delta, threshold):
    return "+" if delta >= threshold else ("-" if delta <= -threshold else "=")


def audit_section():
    got = audit_rows()
    if got is None:
        return []
    table_, docs = got
    sizes = table_["settings"]["sizes"]
    out = ["### What the tuning of each competitor changed, technique by technique", "",
           "Each row is one technique against its base, six rounds of the pair of processes taken alternately (the order flipping), the median of the received rate; the mark is `+` better beyond the "
           "threshold, `-` worse beyond it, `=` within, the threshold being twice the largest spread of the pair ratios of the base against itself (`self-*` rows, "
           "[`ladder_audit_competitors.toml`](../../tools/bench/ladder_audit_competitors.toml)). A technique is kept when it is better beyond the threshold at a size and worse at none. "
           "The files: `results/ladder/competitors/audit/NAME.SIZE.json`; re-take a row with `python3 tools/bench/ladder.py audit --table tools/bench/ladder_audit_competitors.toml "
           "--out results/ladder/competitors/audit --only NAME --force`.", ""]
    head = ["Row", "Technique", "Base"] + [SIZE_TEXT[z] for z in sizes] + ["Thresholds", "Verdict"]
    rows = []
    for e in table_["self"] + table_["delta"]:
        cells, thr, marks = [], [], []
        for z in sizes:
            d = docs.get((e["name"], z))
            if d is None:
                cells.append("-" if e.get("sizes") and z not in e["sizes"] else "not taken")
                continue
            rate = d["metrics"][0]
            sm = d["summary"][rate]
            ref = docs.get((e.get("base") or e["name"], z))
            t = (ref["threshold_percent"][rate] if ref else None) or sm["pair_spread_percent"] * 2.0
            thr.append("%.1f" % t)
            if "base" in e:
                marks.append(judge(sm["delta_percent"], t))
                cells.append("%+.1f %% (%s)" % (sm["delta_percent"], marks[-1]))
            else:
                cells.append("spread %.1f %%" % sm["pair_spread_percent"])
        if "base" not in e:
            verdict = "self"
        elif "-" in marks:
            verdict = "worse beyond at some size: not kept"
        elif "+" in marks:
            verdict = "better beyond at some size, worse at none: **kept**"
        else:
            verdict = "within at every size: not kept"
        rows.append(["`%s`" % e["name"], e.get("technique", "the base against itself"), "`%s`" % e["base"] if "base" in e else ""] + cells + [" / ".join(thr) + " %", verdict])
    out += table(head, rows)
    return out


def problems(doc):
    """What is wrong with the take: a row with no run, a library row that did not deliver every message once, a baseline run that ended with a failure other than loss."""
    if doc is None:
        return ["%s is not there (%s)" % (TAKE, TAKE_COMMAND)]
    out = []
    for c in doc["cases"]:
        if len(c["runs"]) != doc["rounds"]:
            out.append("`%s`: %d runs of %d rounds (%d failed)" % (c["key"], len(c["runs"]), doc["rounds"], len(c["failed"])))
            continue
        if c["kind"] == "calls" and not all(r.get("all_once") for r in c["runs"]):
            out.append("`%s`: a run did not deliver every message once" % c["key"])
        if c["kind"] == "bench":
            for r in c["runs"]:
                # a datagram that is lost is missing, uncounted at the sender and never completes: the verdicts that say so are the program's to fail, and only with loss
                lossy = c["group"] == "udp" and (r.get("loss_percent") or 0) > 0
                bad = [f for f in r.get("failed", []) if not (lossy and f in ("loss_accounting", "eventual_completion", "unique_delivery"))]
                if r["exit"][0] not in (0, 1) or r["exit"][1] not in (0, 1) or bad:
                    out.append("`%s`: a run ended with exits %s and failed verdicts %s" % (c["key"], r["exit"], r.get("failed")))
                    break
    keys = {c["key"] for c in doc["cases"]}
    for size in SIZES:
        for need in ("mdp-calls-sendrecv", "tcp-main-consume", "tcp-before-consume", "tcp-main-verified", "udp-main-consume", "sctp-consume", "raw-tcp"):
            if "%s-%d" % (need, size) not in keys:
                out.append("`%s-%d` was not taken" % (need, size))
    return out


def section(doc):
    if doc is None:
        return []
    fp = doc["fingerprint"]
    state = fp["state"]
    out = ["## The library against the competitors", "",
           "One pair of processes over the loopback, one way, at 1 KiB, 4 KiB, 64 KiB and 1 MiB; the library through the calls of its smallest application and through `mdp_peer`, and framed TCP, raw UDP and SCTP "
           "(`tcp_framed`, `udp_mmsg`, `sctp_msg`: [baselines.md](../../docs/baselines.md)) **as they were** (the build of commit `%s` of this repository) and **as they are** after their "
           "own tuning ([the audit below](#what-the-tuning-of-each-competitor-changed-technique-by-technique)). **Orientation only**, and a comparison of different things: read the table of what each gives first. "
           "Taken by `%s` (every run with its command, the host state and the verdicts of the run in [`competitors.json`](../ladder/competitors.json))." % (
               doc["before"]["bench"][:12], TAKE_COMMAND), "",
           "**Conditions**, the same for every row: %d rounds of the whole list, one after the other, the first row of a round moving; a window of %g s after %g s of warm-up; a rest of 3 s between two runs and "
           "the busy share of the CPUs waited on before each run; mains power %s, platform profile %s, governor %s at the start, load %s; a run on which mains power went offline is thrown away and taken again. "
           "The library: both processes on CPUs %s, at its defaults, the messages open as in the rows above for the size. The competitors: the sender on CPU 2, the receiver on CPU 4, one thread each "
           "(the CPUs of the library's rows are four; a competitor with one thread a side uses two of them, the CPU a message says what each spends). Built from `mdp` `%s`, `mdp-bench` `%s`. "
           "The **consume form** (`--no-verify`) writes and reads no payload on either side, as the library's consume-only rows; the **verified form** writes and checks the peer's payload (the checksum "
           "and the fill, shared with `mdp_peer`, are most of the time of a message there). **CPU ns a message** is the on-CPU time of every thread of both processes in the window over its messages, "
           "the loopback's softirq inside it where it runs in the sender's or receiver's context; the raw rows take it from the busy time of the CPU." % (
               doc["rounds"], doc["seconds"], doc["warmup"], "online" if state.get("ac_online") else "OFFLINE", state.get("platform_profile"),
               ", ".join("%s x%d" % kv for kv in sorted(state.get("governor", {}).items())), " ".join("%.2f" % x for x in state.get("load", [])), doc["library_cpus"], doc["revisions"]["mdp"][:8], doc["revisions"]["bench"][:8]), "",
           "**What each gives:**", ""]
    out += table(["", "MDP", "`tcp_framed`", "`udp_mmsg`", "`sctp_msg`"], [list(r) for r in GIVES])
    for size in SIZES:
        out += size_section(doc, size)
    out += ["### Who is ahead, and by how much", ""] + verdict_sentences(doc) + [""]
    out += audit_section()
    return out
