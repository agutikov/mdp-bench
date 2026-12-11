#!/usr/bin/env python3
"""Self-test of the pages of tools/results on their inputs, nothing measured: a row of the library is in the table of the message size
its runs sent (the number in a point's name is not its size), the sections at 1 KiB hold no run of another size, and a function of
the interface without a row is reported; the examples and the competitors: what makes a take incomplete; the memory section: its sums
from a take of known numbers, the claims it makes of the committed take, and that a take that stops saying one is refused."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/results"))
sys.path.insert(0, str(ROOT / "tools"))
import competitors_page  # noqa: E402
import ladder_page as ladder  # noqa: E402
import memory_bound  # noqa: E402
import memory_page  # noqa: E402

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("  FAILED: " + what)


def library_case(key, size):
    run = {"rate": 1e6, "send_ns": 100.0, "recv_ns": 200.0, "size": size, "pattern": "reqresp", "cpus": "2,4,6,8", "command": ["mdp_peer", "--consume-only"], "threads": {}}
    return {"key": key, "group": "library4k", "label": key, "kind": "peer", "runs": [run], "failed": []}


def test_sizes():
    doc = {"cases": [library_case("p-rr-1024-requests", 4096), library_case("p-small", 64)]}
    placed = {size: [key for key, _, _ in ladder.table_for({}, doc, size) if key.startswith("3")] for size in ladder.SIZES}
    check(placed == {64: ["3p-small"], 1024: [], 4096: ["3p-rr-1024-requests"]}, "a library row is in the table of the size its runs sent: %s" % placed)

    levels = json.loads(ladder.LEVELS.read_text())
    at_1k = {key for key, _, _, _ in ladder.CHAIN} | {c["key"] for c in levels["cases"] for names, _, _, _ in ladder.LIBRARY_GROUPS if c["group"] in names}
    sizes = {c["key"]: {r["size"] for r in c["runs"]} for c in levels["cases"] if c["kind"] == "peer" and c["key"] in at_1k}
    check(len(sizes) > 20, "the library's runs at 1 KiB were found")
    check(all(v == {1024} for v in sizes.values()), "no run of another size in a section at 1 KiB: %s" % {k: v for k, v in sizes.items() if v != {1024}})
    check({key for key, _, _, _ in ladder.CHAIN} <= {c["key"] for c in levels["cases"] if c["runs"]}, "every level of the ladder was taken")


def test_functions():
    doc = json.loads(ladder.LEVELS.read_text())
    check(len(ladder.declared()) > 30, "the member functions of mdp::context and of the batch objects are read from their headers")
    check("batch_sender::claim(want)" in ladder.declared(), "those of an object are named after it")
    check(ladder.check_functions(doc) == ([], []), "the committed take has a row for each")
    doc["idle"] = [r for r in doc["idle"] if r["function"] != "peer_count()"] + [{"function": "no_such()", "note": "", "ns": 1.0, "calls": 1}]
    check(ladder.check_functions(doc) == (["peer_count()"], ["no_such()"]), "a function with no row and a row with no function are reported")


def example_cell(key, rate):
    run = {"rate": rate, "unit": "operations/s", "exit": 0, "cpu_ns": {"client": 900.0, "server": 400.0, "source": 90.0, "sink": 80.0},
           "threads": {"client": {"app": 500.0, "mdp-engine": 400.0}, "server": {"app": 150.0, "mdp-engine": 250.0}, "source": {"a": 90.0}, "sink": {"a": 80.0}},
           "client": {"read": {"p50_us": 300, "p99_us": 600}}}
    return {"key": key, "side": ladder.SIDE, "label": key, "kind": key, "runs": [dict(run, rate=rate * f) for f in (0.99, 1.0, 1.01)], "failed": [],
            "allocations": {"per_operation": {"client": 0.5, "server": 0.25}}}


def test_examples():
    folders = {"echo", "stream", "blockfile", "filecopy", "chat"}
    doc = {"rounds": 3, "placement": {"receiving_side_cpus": "2,4", "sending_side_cpus": "6,8", "blockfile_client_cpus": "6,8,10", "rest_s": 15, "trim_s": 1.0},
           "sides": {ladder.SIDE: {"mdp": "0" * 40}},
           "cases": [example_cell(k, 1e6) for k, _, _, _, _ in ladder.EXAMPLE_CASES]}
    check(ladder.check_examples(doc, folders) == [], "a take with every case is complete: %s" % ladder.check_examples(doc, folders))
    check(ladder.check_examples(doc, folders | {"new"}) == ["example `new` has no case"], "an example without a case is reported")
    gap = dict(doc, cases=[c for c in doc["cases"] if c["key"] != "blockfile"])
    check(ladder.check_examples(gap, folders) == ["case `blockfile` was not taken"], "a case that was not taken is reported: %s" % ladder.check_examples(gap, folders))
    failed = json.loads(json.dumps(doc))
    failed["cases"][0]["runs"][0]["exit"] = 1
    check(len(ladder.check_examples(failed, folders)) == 1, "a run that did not end well is reported")
    check(ladder.check_examples(None)[-1].endswith("is not there (tools/bench/ladder.py take --rungs e)"), "no take at all is reported")
    page = "\n".join(ladder.examples_section(doc))
    check("`blockfile`" in page and "300 us / 600 us" in page, "the section has a row for each case and the latency of the blockfile")
    check("`chat` is not run" in page, "the example that is not run says why")
    committed = ladder.examples_doc()
    check(ladder.check_examples(committed) == [], "the committed take has every example of its commit: %s" % ladder.check_examples(committed))


def memory_cell(key, group, mode, size, threads, gbs, pool="256MiB", extra=(), huge=0):
    runs = [{"payload_gbytes_per_s": g, "blocks_per_s": g * 1e9 / size, "anon_huge_kb": huge, "round": i + 1} for i, g in enumerate(gbs)]
    return {"key": key, "group": group, "mode": mode, "size": size, "threads": threads, "pool": pool, "extra": list(extra), "command": ["raw_mem", mode, "--size", str(size)], "runs": runs, "failed": []}


def test_memory():
    peak = memory_bound.bus_bytes_per_s()
    check(abs(peak / 1e9 - 89.6) < 1e-9, "the peak of the bus is 5600 MT/s x 8 B x 2 channels = 89.6 GB/s")
    doc = {"cells": [memory_cell("dram-copy-1024-t1", "dram", "copy", 1024, "1", [10.0, 12.0, 11.0]), memory_cell("dram-copy-1024-t8", "dram", "copy", 1024, "8", [28.0, 30.0, 29.0]),
                     memory_cell("dram-read-1024-t32", "pass", "read", 1024, "32", [80.0, 82.0, 81.0], pool="128MiB")]}
    m = memory_page.Memory(doc)
    check(m.copy(1024, "1").median == 11.0 and m.copy(1024, "1").least == 10.0 and m.copy(1024, "1").most == 12.0, "a cell's figure is the median of its rounds with the least and the most")
    check(m.copy(1024, "1").gb_text() == "11.0 (10.0..12.0)", "its text: %s" % m.copy(1024, "1").gb_text())
    check(m.best_copy().threads == "8" and m.read_limit()[0] == 81.0, "the best copy and the read limit are the largest medians")
    rate = 11.0e9 / 1024
    text = memory_page.of_the_model(doc, 1024, rate)
    want = "%.0f..%.0f %% of the bus peak as traffic (2 to 3 bytes a byte copied), %.0f %% of the best copy of this size (8 threads)" % (
        100 * 11.0e9 * 2 / peak, 100 * 11.0e9 * 3 / peak, 100 * 11.0 / 29.0)
    check(text == want, "'of the model' of one copy: its traffic over the peak and its rate over the best copy of its size: %s" % text)

    cached = memory_page.of_the_model(doc, 1024, 2 * rate, in_cache=True)
    check(cached == "none of it on the bus (the data stays in cache); 0.8 times the best copy of this size through memory (8 threads)", "a copy in cache is read against the best copy through memory: %s" % cached)

    memory = json.loads(ladder.MEMORY.read_text())
    check(memory_page.failed_claims(memory) == [], "the committed memory take says what the section claims: %s" % memory_page.failed_claims(memory))
    levels = ladder.levels_of(json.loads(ladder.LEVELS.read_text()))
    page = "\n".join(memory_page.section(memory, levels["mem"]))
    best = memory_page.Memory(memory).best_copy()
    check("**%.1f GB/s**" % best.median in page and best.command in page, "the section names the most a copy got and the command that took it")
    check(memory_page.TAKE_COMMAND in page and "#the-memory-at-1-kib-and-above" in "\n".join(ladder.render(json.loads(ladder.TAKE.read_text()), json.loads(ladder.LEVELS.read_text()), memory).splitlines()),
          "the take's command is on the page, and row 1 points to the section")
    for heading in ("Bytes copied a second", "Copies a second", "In cache", "A pass that only reads", "What limits one thread at 1 KiB", "What 6 M messages a second"):
        check(heading in page, "the section has its table: %s" % heading)
    bad = json.loads(ladder.MEMORY.read_text())
    for c in bad["cells"]:
        if c["key"] == "limit-huge-t1":
            for r in c["runs"]:
                r["payload_gbytes_per_s"] *= 2
    check(memory_page.failed_claims(bad) == ["huge pages change one thread's copy of 1 KiB by less than 10 %"], "a take that stops saying a claim is reported: %s" % memory_page.failed_claims(bad))
    sized = ladder.table_for(json.loads(ladder.TAKE.read_text()), {"cases": []}, 4096, memory)
    row = next(r for k, r, _ in sized if k == "0m1")
    check(row.model_text == memory_page.of_the_model(memory, 4096, row.rate), "the memory row of a size page is read against the memory, not against the datagram model")


def competitor_cell(key, size, group, label, kind, rate, send_ns=100.0, recv_ns=80.0, failed=(), loss=0.0, rounds=3):
    runs = [{"rate": rate * f, "send_ns": send_ns, "recv_ns": recv_ns, "loss_percent": loss, "exit": [0, 0], "failed": list(failed), "all_once": True, "round": i + 1}
            for i, f in enumerate((0.99, 1.0, 1.01)[:rounds])]
    return {"key": key, "size": size, "group": group, "label": label, "kind": kind, "runs": runs, "failed": []}


def competitor_take():
    cases = []
    for size, mdp, tcp, udp in ((1024, 5e6, 8e6, 7e6), (4096, 2e6, 3e6, 2.5e6), (65536, 1.2e5, 2.9e5, 1.4e5), (1048576, 9000, 18000, 9000)):
        cases += [competitor_cell("mdp-calls-sendrecv-%d" % size, size, "mdp", "MDP, mdp_calls: send(), poll_events(), receive()", "calls", mdp),
                  competitor_cell("mdp-peer-consume-%d" % size, size, "mdp", "MDP, mdp_peer consuming", "peer", mdp * 0.9),
                  competitor_cell("mdp-peer-writing-%d" % size, size, "mdp", "MDP, mdp_peer writing and checking the payload", "peer", mdp * 0.3),
                  competitor_cell("tcp-before-consume-%d" % size, size, "tcp", "tcp_framed as it was, consume", "bench", tcp * 0.1),
                  competitor_cell("tcp-main-consume-%d" % size, size, "tcp", "tcp_framed tuned, consume", "bench", tcp),
                  competitor_cell("tcp-main-verified-%d" % size, size, "tcp", "tcp_framed tuned, verified", "bench", tcp * 0.2),
                  competitor_cell("udp-main-consume-%d" % size, size, "udp", "udp_mmsg tuned, consume, datagrams of 1024 B", "bench", udp, failed=("loss_accounting",), loss=1.5),
                  competitor_cell("sctp-consume-%d" % size, size, "sctp", "sctp_msg, consume", "bench", tcp * 0.15),
                  competitor_cell("raw-tcp-%d" % size, size, "raw", "raw_tcp", "raw", tcp * 1.5)]
    return {"rounds": 3, "seconds": 3.0, "warmup": 1.0, "library_cpus": "2,4,6,8", "before": {"bench": "0" * 40},
            "revisions": {"mdp": "1" * 40, "bench": "2" * 40}, "fingerprint": {"state": {"ac_online": True, "platform_profile": "performance", "governor_summary": "performance x7", "load": [0.1, 0.1, 0.1]}},
            "cases": cases}


def test_competitors():
    doc = competitor_take()
    check(competitors_page.problems(doc) == [], "a take with every row and every verdict is complete: %s" % competitors_page.problems(doc))
    page = "\n".join(competitors_page.section(doc))
    check("### 1 KiB" in page and "### 1 MiB" in page and "Of 6 M" in page, "a table for each size, the 6 M line at 1 KiB")
    check("the library is 62 %" in page.replace("**", "") or "62 %" in page, "the page says how far the library is from the best competitor: derived from the rows")
    check("`loss_accounting` failed" in page and "1.50 %" in page, "the loss of a datagram run is on the row, and its failed verdict")
    gap = json.loads(json.dumps(doc))
    gap["cases"] = [c for c in gap["cases"] if c["key"] != "tcp-main-consume-4096"]
    check(competitors_page.problems(gap) == ["`tcp-main-consume-4096` was not taken"], "a row that was not taken is reported: %s" % competitors_page.problems(gap))
    short = json.loads(json.dumps(doc))
    short["cases"][0]["runs"] = short["cases"][0]["runs"][:2]
    check(len(competitors_page.problems(short)) == 1 and "2 runs of 3 rounds" in competitors_page.problems(short)[0], "a row with fewer runs than rounds is reported")
    wrong = json.loads(json.dumps(doc))
    wrong["cases"][0]["runs"][0]["all_once"] = False
    check(any("every message once" in p for p in competitors_page.problems(wrong)), "a library run that lost a message is reported")
    bad = json.loads(json.dumps(doc))
    next(c for c in bad["cases"] if c["key"] == "tcp-main-consume-1024")["runs"][0]["failed"] = ["integrity"]
    check(any("integrity" in p for p in competitors_page.problems(bad)), "a TCP run that failed a verdict is reported (loss is the UDP program's to have)")
    lossless = json.loads(json.dumps(doc))
    next(c for c in lossless["cases"] if c["key"] == "udp-main-consume-1024")["runs"][0]["loss_percent"] = 0.0
    check(any("loss_accounting" in p for p in competitors_page.problems(lossless)), "a UDP run that failed a loss verdict with no datagram lost is reported")
    check(competitors_page.problems(None)[0].endswith("(%s)" % competitors_page.TAKE_COMMAND), "no take at all is reported")
    committed = ladder.competitors_doc()
    if committed is not None:
        check(competitors_page.problems(committed) == [], "the committed take is complete: %s" % competitors_page.problems(committed))


test_sizes()
test_functions()
test_competitors()
test_memory()
test_examples()
if failures:
    print("%d failure(s)" % len(failures))
    sys.exit(1)
print("result pages: ok")
