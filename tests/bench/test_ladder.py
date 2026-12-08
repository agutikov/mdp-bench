#!/usr/bin/env python3
"""test_ladder.py

Self-test of tools/bench/ladder.py without a measurement: the pairs and their spread, the verdict against a threshold, the discard of a
take on which mains power went offline, the reading of /proc/stat, the table of the audit, and that the table of settings parses and
every row names a program and a base that exist. Nothing here reads a clock or the speed of the machine.
"""
import json
import os
import re
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
import ladder  # noqa: E402
import ladder_levels  # noqa: E402

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("  FAILED: " + what)


def fake_state(sequence):
    """host_state() answering from `sequence` of AC states, then True."""
    items = list(sequence)

    def state():
        ac = items.pop(0) if items else True
        return {"ac_online": ac, "platform_profile": "performance", "governor": {"performance": 1}, "orientation_only": not ac, "reasons": [] if ac else ["mains power offline"],
                "load": None, "time": "t"}
    return state


def test_measured():
    real = ladder.host_state
    try:
        calls = []

        def fn():
            calls.append(1)
            return {"v": len(calls)}
        # AC on before and after: one attempt
        ladder.host_state = fake_state([True, True])
        m = ladder.measured("x", fn, log=open(os.devnull, "w"))
        check(m["attempts"] == 1 and m["result"] == {"v": 1} and not m["discarded"], "a take with mains power throughout is kept as it is")
        # offline after the first attempt: discarded, taken again
        calls.clear()
        ladder.host_state = fake_state([True, False, True, True])
        m = ladder.measured("x", fn, log=open(os.devnull, "w"))
        check(m["attempts"] == 2 and m["result"] == {"v": 2} and len(m["discarded"]) == 1 and "offline" in m["discarded"][0]["why"], "a take that saw mains power go offline is discarded and taken again")
        # always offline: the take is refused
        ladder.host_state = fake_state([False] * 40)
        real_sleep, ladder.time.sleep = ladder.time.sleep, lambda s: None
        try:
            ladder.measured("x", fn, attempts=2, log=open(os.devnull, "w"))
            check(False, "a host that stays on battery gives no take")
        except ladder.PowerLost:
            pass
        finally:
            ladder.time.sleep = real_sleep
    finally:
        ladder.host_state = real


def test_stalled():
    """A cell on which an SCTP retransmission timer expired is taken again; on the last attempt it is kept, with the reason."""
    real = ladder.host_state
    try:
        ladder.host_state = fake_state([True] * 20)
        results = [{"sctp_stack": {"t3_expireds": 1}}, {"sctp_stack": {"t3_expireds": 0}}]
        m = ladder.measured("x", lambda: results.pop(0), log=open(os.devnull, "w"))
        check(m["attempts"] == 2 and m["result"]["sctp_stack"]["t3_expireds"] == 0 and "retransmission timer" in m["discarded"][0]["why"], "a cell with a stall is taken again")
        m = ladder.measured("x", lambda: {"sctp_stack": {"t3_expireds": 2}}, attempts=2, log=open(os.devnull, "w"))
        check(m["attempts"] == 2 and m["orientation_only"] and any("retransmission timer" in r for r in m["reasons"]), "the last attempt is kept and says it holds a stall")
        check(not ladder.sctp_stalled({"rates": {}}) and not ladder.sctp_stalled(None), "a result without the counters is not a stall")
    finally:
        ladder.host_state = real


def test_ab():
    # a stand-in program: run_variant answers from a table, B is 10 % above A with a spread of 2 % in the pairs
    values = {"a": [100.0, 102.0, 98.0, 101.0, 99.0, 100.0], "b": [110.0, 111.0, 109.0, 112.0, 108.0, 110.0]}
    seen = {"a": 0, "b": 0}
    real_variant, real_state = ladder.run_variant, ladder.host_state
    try:
        def variant(progs, program, line, seconds):
            side = "a" if line == "A" else "b"
            v = values[side][seen[side]]
            seen[side] += 1
            return {"rates": {"recv_datagrams_per_s": v}, "cpu_busy": {"send": {"busy_cores": 1.0}}, "lost": 0,
                    "window": {"send_datagrams": 1000}, "lost_in_window": 0}
        ladder.run_variant = variant
        ladder.host_state = fake_state([True] * 100)
        doc = ladder.ab_run(None, "raw_mmsg", "A", "B", 6, 1.0, log=open(os.devnull, "w"))
    finally:
        ladder.run_variant, ladder.host_state = real_variant, real_state
    s = doc["summary"]["rates.recv_datagrams_per_s"]
    check(abs(s["a_median"] - 100.0) < 1e-9 and abs(s["b_median"] - 110.0) < 1e-9 and abs(s["delta_percent"] - 10.0) < 1e-9, "medians and delta of the pairs")
    ratios = [y / x for x, y in zip(values["a"], values["b"])]
    check(abs(s["ratio_least"] - min(ratios)) < 1e-12 and abs(s["ratio_largest"] - max(ratios)) < 1e-12, "least and largest ratio within the pairs")
    check(abs(s["pair_spread_percent"] - (max(ratios) - min(ratios)) * 100) < 1e-9, "spread is largest minus least, in percent")
    check(abs(doc["threshold_percent"]["rates.recv_datagrams_per_s"] - 2 * s["pair_spread_percent"]) < 1e-9, "the threshold is twice the spread")
    check([r["order"] for r in doc["rounds"]] == ["ab", "ba", "ab", "ba", "ab", "ba"], "the order flips every round")
    check(doc["self"] is False and doc["loss_percent_median"] == {"a": 0.0, "b": 0.0}, "no loss counted")


def test_judge():
    check(ladder.judge(12.0, 10.0).startswith("better, beyond"), "above the threshold is better, beyond")
    check(ladder.judge(-12.0, 10.0).startswith("worse, beyond"), "below minus the threshold is worse, beyond")
    check(ladder.judge(3.0, 10.0).startswith("within"), "inside is within")
    check(ladder.judge(None, 10.0) == "no number", "no number")


def test_paths_and_lists():
    check(ladder.path_get({"a": {"b": [5, {"c": 7}]}}, "a.b.1.c") == 7, "a dotted path reads into lists and objects")
    check(ladder.cpu_arg([2, 4, 6, 8], 3) == "2,4,6", "the first n CPUs of a list")
    busy, total = ladder.busy_cpus([0])
    check(total >= busy >= 0 and total > 0, "/proc/stat of CPU 0 is read")
    check(ladder.loss_percent({"window": {"send_datagrams": 200}, "lost_in_window": 5}) == 2.5, "loss of a raw run is of the datagrams sent in the window")
    check(ladder.loss_percent({"rate_sent": 100.0, "rate_received": 90.0}) == 10.0, "loss of a pair is the part of the sent rate not received")


def test_table():
    with open(os.path.join(ROOT, "tools", "bench", "ladder_audit.toml"), "rb") as f:
        table = tomllib.load(f)
    names = set()
    for row in table["self"] + table["delta"]:
        check(row["name"] not in names, "%s: a name once" % row["name"])
        names.add(row["name"])
        check(row["program"] in table["base"], "%s: its program has a base line" % row["name"])
    for row in table["delta"]:
        check(row.get("base") in {s["name"] for s in table["self"]}, "%s: its base is a self row" % row["name"])
        check("technique" in row and "b" in row, "%s: a technique and a setting B" % row["name"])
    check(table["settings"]["rounds"] >= 6, "at least six rounds, the threshold's own")
    # every line fills with a size
    for row in table["self"] + table["delta"]:
        for key in ("a", "b"):
            if key in row:
                row[key].format(size=64, rest=44, size8=512, seconds="1s")


def config_keys():
    """The keys of the library's configuration, read from the header of the tree of mdp."""
    source = os.environ.get("MDP_SOURCE")
    if not source:
        return None
    with open(os.path.join(source, "include", "mdp", "config.h"), encoding="utf8") as f:
        return set(re.findall(r"^\s*X\((\w+),", f.read(), flags=re.M))


def test_levels_list():
    every = ladder_levels.cases()
    check(len({c.key for c in every}) == len(every), "every level has a key of its own")
    keys = config_keys()
    for c in every:
        text = c.how.get("config", "")
        if c.kind == "calls" and "--config" in c.how["args"]:
            text = c.how["args"][c.how["args"].index("--config") + 1]
        for pair in text.split(";") if text else []:
            check("=" in pair and (keys is None or pair.split("=")[0] in keys), "%s: %s is a key of the library" % (c.key, pair))
    check(keys is None or len(keys) > 30, "the keys of the library were read")
    peers = [c for c in every if c.kind == "peer"]
    check(all(c.how["size"] == (4096 if c.group == "library4k" else 1024) for c in peers), "the size of a peer's case is that of its group")
    check(all(c.how["build"] in ("main", "jemalloc", "tcmalloc", "mimalloc", "map", "probe") for c in peers), "a case names a build the take makes")


def test_levels_rounds():
    """The rounds are interleaved over the cases, and a case that fails is recorded and the others are taken."""
    order = []

    class FakeRunner:
        def __init__(self, *args):
            pass

        def run(self, case):
            order.append(case.key)
            if case.key == "udp":
                raise RuntimeError("no such thing in " + ladder_levels.ROOT + os.sep + "build")
            return {"rate": 1.0}

    class FakeLadder:
        wait_for_quiet = staticmethod(lambda: 0.0)

        @staticmethod
        def measured(label, fn, log=None):
            return {"result": fn(), "before": {"load": [0.0]}, "reasons": [], "discarded": []}

    real = ladder_levels.Runner
    try:
        ladder_levels.Runner = FakeRunner
        doc = ladder_levels.take({}, FakeLadder, rounds=2, only={"mem", "udp"}, log=open(os.devnull, "w"))
    finally:
        ladder_levels.Runner = real
    check(order == ["mem", "udp", "mem", "udp"], "one round after the other: %s" % order)
    cases = {c["key"]: c for c in doc["cases"]}
    check(len(cases["mem"]["runs"]) == 2 and not cases["mem"]["failed"], "the runs of a case")
    check(not cases["udp"]["runs"] and len(cases["udp"]["failed"]) == 2 and ladder_levels.ROOT not in cases["udp"]["failed"][0]["why"],
          "a failed run is recorded, without the place of the tree")
    check("idle" not in doc, "the calls beside the data path are taken with the whole list or by name")


def test_quiet():
    real, real_sleep = ladder.hostenv.busy_share, ladder.time.sleep
    try:
        shares = [0.5, 0.3, 0.02, 0.9]
        ladder.hostenv.busy_share = lambda cpus, seconds=0.5: shares.pop(0)
        ladder.time.sleep = lambda s: None
        check(ladder.wait_for_quiet() == 0.02 and shares == [0.9], "a cell waits until its CPUs are quiet")
        shares[:] = [0.5] * 3
        check(ladder.wait_for_quiet(tries=3) == 0.5, "and is taken with the share it has after the last try")
    finally:
        ladder.hostenv.busy_share, ladder.time.sleep = real, real_sleep


def main():
    test_levels_list()
    test_levels_rounds()
    test_quiet()
    test_measured()
    test_stalled()
    test_ab()
    test_judge()
    test_paths_and_lists()
    test_table()
    if failures:
        print("%d failure(s)" % len(failures))
        return 1
    print("ladder: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
