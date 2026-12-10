#!/usr/bin/env python3
"""test_chain.py

Self-test of tools/bench/chain.py and tools/bench/lib/older.py without a measurement: the order of the builds turns at each point and
is reversed in every second round, so each build runs first and last; the points of the sets are taken as named and a point named twice
is refused; the summary of a take reads each run by the folder recorded for it and lists a run that does not count with its reason; a
build whose tree has this tree's layouts is judged by this tree's tools, another by its own; a recorded take is turned back into its
command and its builds into the builds to make. No clock is read, no peer runs and nothing is built.
"""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
import chain  # noqa: E402
from lib import older  # noqa: E402
import previous_layout  # noqa: E402

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("  FAILED: " + what)


def test_order():
    names = ["a", "b", "c"]
    for rnd in (1, 2):
        seen = [chain.order_of(names, rnd, i) for i in range(len(names))]
        check(all(sorted(o) == names for o in seen), "every build runs once at every point")
        check(sorted(o[0] for o in seen) == names and sorted(o[-1] for o in seen) == names, "each build is first once and last once over as many points")
    check(chain.order_of(names, 1, 0) == ["a", "b", "c"] and chain.order_of(names, 2, 0) == ["a", "c", "b"], "the second round is reversed: %s" % chain.order_of(names, 2, 0))


def test_points():
    quick = os.path.join(ROOT, "tools", "bench", "quick.toml")
    got = [p.id for _, p in chain.points_of([quick + ":rr-64,loss-1", os.path.join(ROOT, "tools", "bench", "quick_1k.toml") + ":oneway-1k"])]
    check(got == ["rr-64", "loss-1", "oneway-1k"], "the points named, set by set: %s" % got)
    for bad in ([quick + ":no-such"], [quick + ":rr-64", quick + ":rr-64"]):
        try:
            chain.points_of(bad)
            check(False, "refused: %s" % bad)
        except chain.ChainError:
            pass


def test_summary():
    with tempfile.TemporaryDirectory() as d:
        run = os.path.join(d, "a", "s", "f1")
        os.makedirs(run)
        with open(os.path.join(run, "status.json"), "w") as f:
            json.dump({"state": "failed", "reason": "it did not start"}, f)
        chain.save(d, {"schema": chain.SCHEMA, "sides": {"a": {}}, "order": ["a"], "takes": [],
                       "points": [{"id": "p", "set": "q", "sweep": "s", "what": "w", "latency": False}],
                       "folders": {"a": {"p": {"1": "f1", "2": "never-made"}}}})
        got = chain.summary_of(d)["runs"]
        check(len(got) == 1 and got[0]["round"] == 1 and got[0]["counted"] is False and "it did not start" in got[0]["reasons"][0],
              "a run that failed is listed with its reason, a round not yet taken is not a row: %s" % got)


class Runner:
    record_builder = None
    record_schema = "this tree's"


def test_older():
    with tempfile.TemporaryDirectory() as d:
        os.makedirs(os.path.join(d, "docs"))
        for name in older.LAYOUTS:
            with open(os.path.join(d, name), "w") as f:
                json.dump({"x-schema-version": 1}, f)
        r = Runner()
        check(older.use(r, ROOT, ROOT) is False and r.record_builder is None, "this tree is judged by its own tools")
        check(older.use(r, None, ROOT) is False, "a build of one tree with its own peer is left alone")
        check(older.use(r, d, ROOT) is True and r.record_builder is not None and r.record_schema == os.path.join(d, "docs", "run-schema.json"),
              "a tree of other layouts is judged by its tools and its schema")
        path = os.path.join(d, "x.json")
        for p in (path, path + previous_layout.SUFFIX):
            with open(p, "w") as f:
                f.write("{}")
        kept = older.as_written({"json": path, "csv": os.path.join(d, "x.csv"), "previous_layout": True})
        check(kept["json"] == path + previous_layout.SUFFIX and kept["csv"] == os.path.join(d, "x.csv") and kept["previous_layout"] is False,
              "an older tree reads the files as its peer wrote them: %s" % kept)


def test_again():
    recorded = ["chain.py", "take", "--out", "<repo>/runs/x", "--rounds", "6", "--set", "tools/bench/quick.toml:rr-1", "--set",
                "<repo>/tools/bench/quick_1k.toml", "--skip", "a:oneway-1k", "a=<repo>/build/sides/a/bench-release", "b=<repo>/b"]
    got = chain.take_command(recorded, "/o", {"a": "/A", "b": "/B"}, 2)
    check(got == ["take", "--out", "/o", "--rounds", "2", "--set", os.path.join(ROOT, "tools/bench/quick.toml:rr-1"), "--set",
                  os.path.join(ROOT, "tools/bench/quick_1k.toml"), "--skip", "a:oneway-1k", "a=/A", "b=/B"], "the take with new folders: %s" % got)
    check(chain.take_command(recorded, "/o", {"a": "/A", "b": "/B"})[4] == "6", "the rounds as recorded")
    made = []

    def make(name, mdp, bench, root, mdp_options, bench_options):
        made.append(("make", name, mdp, bench, mdp_options, bench_options))
        return "/made/" + name

    def config(name, source, keys, root):
        made.append(("config", name, source, keys))
        return "/made/" + name

    plain = {"name": "a", "mdp": "1" * 40, "bench": "2" * 40, "dirty": False}
    with_keys = dict(plain, name="b", made_with={"config": "k=1", "mdp_options": ["o=2"]})
    first, second = chain.build_of(plain, make, config, "/r"), chain.build_of(with_keys, make, config, "/r")
    check(first == "/made/again-1111111111-2222222222" and second != first, "one folder a build: %s %s" % (first, second))
    check([m[0] for m in made] == ["make", "make", "config"] and made[1][4] == ["o=2"] and made[2][3] == "k=1" and made[2][2] == "/made/" + made[1][1],
          "options are built, keys are set on that build: %s" % made)
    for bad in (dict(plain, dirty=True), dict(plain, made_with={"preload": "x.so"})):
        try:
            chain.build_of(bad, make, config, "/r")
            check(False, "refused: %s" % bad)
        except chain.ChainError:
            pass


for test in (test_order, test_points, test_summary, test_older, test_again):
    test()
print("test_chain: %d failed" % len(failures))
sys.exit(1 if failures else 0)
