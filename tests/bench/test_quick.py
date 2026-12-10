#!/usr/bin/env python3
"""test_quick.py [MDP_PEER]

The quick set (tools/bench/quick.toml, tools/bench/lib/quickset.py, `run_benchmarks.sh quick`, docs/quick-set.md). No assertion reads a clock or
the speed of the machine.

  * the set: eleven points and a twelfth that is optional (taken by name, not in a pass or its bound), each of a sweep that exists with the library's variant, its value and pinned parameters valid, its warm-up inside its
    window, 4 KiB messages and 4 KiB blocks everywhere but the three points whose purpose is another size, and the bound of a pass computed from
    the windows and the cost constants inside the budget of the file; the page docs/quick-set.md names every point with its window;
  * the report on synthetic records with numbers computed by hand: one build (median, least and largest, spread), two builds (ratio of the
    medians, ratios within the pairs, the threshold of the thresholds file and its floor, the judgement), the keep rule on a target, the
    thresholds derived from a build against itself, a point without a counted run;
  * the pairs: the order flips with the round plus the number of the point (`--dry-run`);
  * with MDP_PEER: a take of two points of its build against itself on the loopback gives a record on each side and a page.
"""
import json
import os
import statistics
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (HERE, os.path.join(ROOT, "tools", "bench"), os.path.join(ROOT, "tools")):
    sys.path.insert(0, p)
import make_report_fixtures as fx  # noqa: E402
import test_ab as tab  # noqa: E402
import test_runner as tr  # noqa: E402
import run as run_tool  # noqa: E402
from lib import ab, quickset as q  # noqa: E402

SUITE_PY = os.path.join(ROOT, "tools", "bench", "suite.py")
PAGE = os.path.join(ROOT, "docs", "quick-set.md")
OTHER_SIZE = {"rr-16k": (16384, 4096), "bulk-1m": (1 << 20, 4096)}   # the points whose purpose is another size: (message, block)

failures = tab.failures
check = tab.check


def test_set():
    doc, points = q.load_set()
    check(len(q.pass_of(points)) == 11 and len(points) == 12, "the set has eleven points and one optional, got %d and %d" % (len(q.pass_of(points)), len(points)))
    check([p.id for p in points if p.optional] == ["rr-1024-consume"] and "rr-1024-consume" not in [p.id for p in q.pass_of(points)] and
          [p.id for p in q.pass_of(points, ["rr-1024-consume"])] == ["rr-1024-consume"], "the optional point is taken only when named")
    for p in points:
        s = p.sweep_of(run_tool.load_sweep)
        run = next(r for r in __import__("plan").expand(s) if r["variant"] == q.VARIANT)
        prm = run["params"]
        want = OTHER_SIZE.get(p.id, (4096, 4096))
        check((prm["size"], prm["block_size"]) == want, "%s: message and block size %s, wanted %s" % (p.id, (prm["size"], prm["block_size"]), want))
        check(p.warmup_s < p.duration_s, "%s: the warm-up is inside the window" % p.id)
        # the consume-only points, and only they, take the mode: every MDP peer of the run gets the flag, nothing else does
        mdp_argv = [pr["argv"] for pr in run["processes"] if pr["argv"][0] == "{mdp_peer}"]
        check(bool(mdp_argv) and all(("--consume-only" in a) == p.id.endswith("-consume") for a in mdp_argv),
              "%s: --consume-only on the peers of the consume-only points only: %s" % (p.id, [("--consume-only" in a) for a in mdp_argv]))
        check((prm["consume_only"] == "on") == p.id.endswith("-consume"), "%s: the parameter consume_only is %s" % (p.id, prm["consume_only"]))
    bound = q.planned_bound(doc, points, run_tool.load_sweep)
    check(bound <= doc["budget_s"], "the bound of a pass, %.1f s, is inside the budget of %g s" % (bound, doc["budget_s"]))
    with open(PAGE) as f:
        text = f.read()
    for p in points:
        check("| `%s` |" % p.id in text and ("%g s" % p.duration_s) in next((l for l in text.splitlines() if l.startswith("| `%s` |" % p.id)), ""),
              "docs/quick-set.md has the row of %s with its window of %g s" % (p.id, p.duration_s))
    check("4 KiB" in text and "mandatory" in text, "the page says the 4 KiB rule")
    got = q.read_thresholds(q.THRESHOLDS)
    ids = {p.id for p in points}
    metrics = set(q.LOWER_IS_BETTER) | {"messages_per_s", "payload_gbytes_per_s"}
    check(got and all(pid in ids and m in metrics and v >= 0 for (pid, m), v in got.items()),
          "every threshold of tools/bench/quick_thresholds.toml names a point of the set and a metric the page judges")


def test_datagram_sizes_set():
    doc, points = q.load_set(os.path.join(ROOT, "tools", "bench", "quick_datagram_sizes.toml"))
    for p in points:
        prm = next(r for r in __import__("plan").expand(p.sweep_of(run_tool.load_sweep)) if r["variant"] == q.VARIANT)["params"]
        want = 1024 if "-1k" in p.id else 8192
        check((prm["size"], prm["block_size"]) == (want, want), "%s: one datagram of %d bytes a message, got %s" % (p.id, want, (prm["size"], prm["block_size"])))
        check((prm["consume_only"] == "on") == p.id.endswith("-consume"), "%s: the parameter consume_only is %s" % (p.id, prm["consume_only"]))
    bound = q.planned_bound(doc, points, run_tool.load_sweep)
    check(bound <= doc["budget_s"], "datagram sizes: the bound of a pass, %.1f s, is inside the budget of %g s" % (bound, doc["budget_s"]))
    got = q.read_thresholds(os.path.join(ROOT, "tools", "bench", "quick_thresholds_datagram_sizes.toml"))
    check(got and {pid for pid, _ in got} == {p.id for p in points}, "every point of the set of datagram sizes has thresholds of its own")
    doc, points = q.load_set(os.path.join(ROOT, "tools", "bench", "quick_batch.toml"))
    check([p.id for p in points] == ["oneway-1k-consume-calls", "oneway-1k-consume-batch"], "the batch set: the point through the single calls and through the batch calls")
    for p in points:
        run = next(r for r in __import__("plan").expand(p.sweep_of(run_tool.load_sweep)) if r["variant"] == q.VARIANT)
        argv = [pr["argv"] for pr in run["processes"] if pr["argv"][0] == "{mdp_peer}"]
        check(bool(argv) and all(("--consume-only" in a) and (("--api" in a) == p.id.endswith("-batch")) for a in argv),
              "%s: consume-only, and --api batch on the peers of the batch point only: %s" % (p.id, argv))
    check(q.planned_bound(doc, points, run_tool.load_sweep) <= doc["budget_s"], "the batch set: the bound of a pass is inside its budget")
    doc, points = q.load_set(os.path.join(ROOT, "tools", "bench", "quick_peers_long.toml"))
    check([p.id for p in points] == ["peers-16"] and points[0].duration_s == 30 and q.planned_bound(doc, points, run_tool.load_sweep) <= doc["budget_s"],
          "the long window of peers-16: one point, 30 s, inside its budget")
    doc, points = q.load_set(os.path.join(ROOT, "tools", "bench", "quick_1k.toml"))
    expanded = [next(r for r in __import__("plan").expand(p.sweep_of(run_tool.load_sweep)) if r["variant"] == q.VARIANT) for p in points]
    argv = [pr["argv"] for run in expanded for pr in run["processes"] if pr["argv"][0] == "{mdp_peer}"]
    check(bool(argv) and all(a[a.index("--block-size") + 1] == "1KiB" for a in argv) and q.planned_bound(doc, points, run_tool.load_sweep) <= doc["budget_s"],
          "the 1 KiB set: 1 KiB blocks at every point, inside its budget")


# ------------------------------------------------------------------------------------------------------------------ report
SET_POINTS = ["oneway-4k", "rr-1024"]
STATE = {"ac_online": True, "platform_profile": "performance", "governor": {"performance": 8}, "orientation_only": False, "reasons": [], "load_average": [0.2, 0.5, 0.9]}
SIDE = {"a": "a" * 40, "b": "b" * 40}
POINT = {"oneway-4k": ("msgsize_iops", "iops", "size", 4096, 4096, "uni"), "rr-1024": ("reqresp_outstanding_mtu9000", "reqresp", "outstanding", 1024, 4096, "reqresp"),
         "rr-1": ("reqresp_outstanding_mtu9000", "reqresp", "outstanding", 1, 4096, "reqresp")}


def write_take(directory, rates, same=False, missing=()):
    """A directory of synthetic records: `rates` {point: {side: [(rate, p99)]}}; `same` makes the two sides one build."""
    pairs = []
    order = list(rates)
    for pid in order:
        sweep, klass, param, value, size, pattern = POINT[pid]
        for k in range(1, len(rates[pid]["a"]) + 1):
            ids = {}
            for side in "ab":
                rate, p99 = rates[pid][side][k - 1]
                rtt = (5000.0, p99, 20000.0) if pattern == "reqresp" else (0, 0, 0)
                commit = SIDE["a"] if same else SIDE[side]
                rid, bench, record = fx.run_record(sweep, klass, "unoptimized", param, value, k, rate, size, rtt, 2000.0, performance=True, pattern=pattern,
                                                   commit=commit, quick=True)
                rid += "-" + side if same else ""
                bench["run_id"] = rid
                ids[side] = rid
                if (pid, side, k) not in missing:
                    fx.write_run(os.path.join(directory, side), sweep, rid, bench, record)
            pairs.append({"point": pid, "sweep": sweep, "value": value, "round": k, "order": ab.order_of(order.index(pid), k), "a": ids["a"], "b": ids["b"]})
    doc = {"schema": 1, "points": order, "takes": [{"command": ["run_benchmarks.sh", "quick", "A", "B"], "tools": "t", "state_before": STATE, "state_after": STATE,
                                                    "rounds": [{"round": k, "seconds": 180.0} for k in range(1, len(rates[order[0]]["a"]) + 1)], "pairs": pairs}]}
    for side in "ab":
        doc[side] = {"name": side, "mdp": SIDE["a"] if same else SIDE[side], "bench": "c" * 40, "dirty": False, "address": SIDE["a"] if same else SIDE[side]}
    q.save(directory, doc)


def thresholds(path, rows):
    with open(path, "w") as f:
        for pid, metric, percent in rows:
            f.write('[[threshold]]\npoint = "%s"\nmetric = "%s"\npercent = %g\n' % (pid, metric, percent))


def rates(a, b, p99_a=None, p99_b=None):
    return {"a": list(zip(a, p99_a or [0] * len(a))), "b": list(zip(b, p99_b or [0] * len(b)))}


def page(directory, noise, thr, targets=()):
    lines, status = q.report(directory, q.SET, thr, noise, targets)
    return "\n".join(lines), status


def test_report(tmp):
    noise = os.path.join(tmp, "noise.json")
    with open(noise, "w") as f:
        json.dump(tab.NOISE, f)
    take = os.path.join(tmp, "take")
    # oneway-4k: medians 400000 and 430000 (+7.5 %), pairs 424/396 = 1.0707 .. 436/404 = 1.0792; rr-1024: rate and p99 equal, p99 of B one bucket up in four of five
    write_take(take, {"oneway-4k": rates([400000, 404000, 396000, 402000, 398000], [430000, 436000, 424000, 433000, 427000]),
                      "rr-1024": rates([60000] * 5, [60000] * 5, [9437] * 5, [9437, 10486, 10486, 10486, 10486])})
    tw = os.path.join(tmp, "thr-wide.toml")
    thresholds(tw, [("oneway-4k", "messages_per_s", 20.0)])
    tn = os.path.join(tmp, "thr-narrow.toml")
    thresholds(tn, [("oneway-4k", "messages_per_s", 2.0)])   # below the floor of the class, 6 %: the floor holds
    text, status = page(take, noise, tw, ["oneway-4k"])
    check("| oneway-4k | messages_per_s | 400000 | 430000 | +7.5 % | 1.071 .. 1.079 | 20 % (measured spread) | within |" in text, "a delta inside its measured threshold is within: " + text[-900:])
    check("**not kept**" in text and status == 1, "a target that is only within its threshold is not kept (exit %d)" % status)
    text, status = page(take, noise, tn, ["oneway-4k"])
    check("| oneway-4k | messages_per_s | 400000 | 430000 | +7.5 % | 1.071 .. 1.079 | 6 % (measured spread) | better, beyond 6 % |" in text and "**kept**" in text and status == 0,
          "the floor of the class holds a threshold below it, the target is better beyond it, kept (exit %d): %s" % (status, text[-900:]))
    # 10486 / 9437 = 1.1112: inside the 12.5 % of a histogram bucket
    check("| rr-1024 | rtt_p99_us | 9437 | 10486 | +11.1 % | 1.000 .. 1.111 | 12.5 % (floor (no measured spread)) | within |" in text, "a round-trip percentile has the bucket as its floor")
    text, status = page(take, noise, os.path.join(tmp, "none.toml"), [])
    check("floor (no measured spread)" in text and "**" not in text.split("## Every point")[0].replace("**Orientation only**", ""), "without a thresholds file every threshold is its floor")
    # B worse: 0.9 of A on rr-1024 rate
    bad = os.path.join(tmp, "bad")
    write_take(bad, {"oneway-4k": rates([400000] * 3, [440000] * 3), "rr-1024": rates([60000] * 3, [54000] * 3, [9437] * 3, [9437] * 3)})
    text, status = page(bad, noise, tn, ["oneway-4k"])
    check("## Worse beyond the threshold" in text and "* rr-1024 messages_per_s: -10.0 % (threshold 6 %)" in text and "**not kept**" in text and status == 1,
          "a point worse beyond its threshold keeps a change that is better elsewhere from being kept (exit %d): %s" % (status, text[:1500]))
    # what is not a throughput rate is listed and decides nothing: CPU and the round trip of rr-1024 are worse here (the records' CPU time is fixed,
    # so a lower rate of the same CPU is more CPU a unit), and so is the rate of the latency point rr-1
    other = os.path.join(tmp, "other")
    write_take(other, {"oneway-4k": rates([400000] * 3, [440000] * 3), "rr-1": rates([60000] * 3, [40000] * 3, [9437] * 3, [18874] * 3)})
    text, status = page(other, noise, tn, ["oneway-4k"])
    check("## Worse beyond the threshold" in text and "* rr-1 messages_per_s: -33.3 %" in text and "* rr-1 rtt_p99_us: +100.0 %" in text,
          "every worse row is listed: " + text[:1500])
    check("**kept**" in text and status == 0, "a latency point and a round trip decide nothing (exit %d): %s" % (status, text[:1500]))
    # one build
    one = os.path.join(tmp, "one")
    write_take(one, {"oneway-4k": rates([400000, 404000, 396000], [400000] * 3)})
    doc = q.load(one)
    doc["b"] = None
    for t in doc["takes"]:
        for pr in t["pairs"]:
            pr["b"] = None
    q.save(one, doc)
    text, status = page(one, noise, tn)
    # median 400000, least 396000, largest 404000, spread (404000 - 396000) / 400000 = 2.0 %
    check("| oneway-4k | one-way 4 KiB, one sender | 7 s (1 s warm-up) | messages_per_s | 400000 | 396000 .. 404000 | 2.0 % | 3 |" in text and status == 0,
          "one build: median, least .. largest, spread (exit %d): %s" % (status, text[-900:]))
    # thresholds from a build against itself: pair ratios 1.0, 1.04, 0.97 -> spread 7.0 %, threshold 14.0 %
    same = os.path.join(tmp, "same")
    write_take(same, {"oneway-4k": rates([100000, 100000, 100000], [100000, 104000, 97000])}, same=True)
    out = os.path.join(tmp, "derived.toml")
    n = q.derive([same], out)
    got = q.read_thresholds(out)
    check(n >= 1 and abs(got[("oneway-4k", "messages_per_s")] - 14.0) < 0.05, "the threshold is twice the spread of the pair ratios, 14.0 %%: %s" % got)
    check(not any(k[0] == "rr-1024" for k in got), "a point not in the take has no threshold")
    try:
        q.derive([take], out)
        check(False, "thresholds are not derived from two different builds")
    except q.QuickError as e:
        check("different builds" in str(e), "two different builds are refused: %s" % e)
    holed = os.path.join(tmp, "holed")
    write_take(holed, {"oneway-4k": rates([400000] * 3, [400000] * 3)}, missing={("oneway-4k", "b", 2)})
    text, status = page(holed, noise, tn)
    check(status == 0 or "no run folder" in text, "a run the take names that is not there is listed: " + text[-400:])
    check("no run folder" in text, "the missing run is listed")


def test_dry_run(tmp):
    lab = tr.fresh(tmp, "dry")
    a, _m, _b = tab.fake_build(lab.root, "first")
    b, _m2, _b2 = tab.fake_build(lab.root, "second")
    r = subprocess.run([sys.executable, SUITE_PY, "quick", a, b, "--no-build", "--dry-run", "--rounds", "2", "--only", "rr-1,rr-64", "--out", os.path.join(lab.root, "q")],
                       capture_output=True, text=True, timeout=120)
    lines = [l.split(" order ")[1][:2] for l in r.stdout.splitlines() if " order " in l]
    check(r.returncode == 0 and lines == ["ab", "ba", "ba", "ab"], "--dry-run: the order flips with the round plus the point: %s %s" % (lines, r.stderr[-300:]))
    check(not os.path.exists(os.path.join(lab.root, "q", q.FILE)), "--dry-run writes nothing")
    for only, want in ((None, 11), ("rr-1024-consume", 1)):
        r = subprocess.run([sys.executable, SUITE_PY, "quick", a, "--no-build", "--dry-run", "--out", os.path.join(lab.root, "q3")] + (["--only", only] if only else []),
                           capture_output=True, text=True, timeout=120)
        ids = [l.split()[2] for l in r.stdout.splitlines() if l.startswith("round 1 ")]
        check(r.returncode == 0 and len(ids) == want and ("oneway-4k-consume" in ids) == (only is None) and ("rr-1024-consume" in ids) == (only is not None),
              "--dry-run %s: the points taken are %s (%s)" % (only or "the pass", ids, r.stderr[-200:]))
    r = subprocess.run([sys.executable, SUITE_PY, "quick", a, b, "--no-build", "--only", "nope", "--out", os.path.join(lab.root, "q2")], capture_output=True, text=True)
    check(r.returncode == 2 and "no such point" in r.stderr, "an unknown point is refused: %s" % r.stderr)
    r = subprocess.run([sys.executable, SUITE_PY, "quick", "--no-build"], capture_output=True, text=True)
    check(r.returncode == 2, "a take needs a build folder: exit %d" % r.returncode)


def test_real(tmp, peer):
    lab = tr.fresh(tmp, "real")
    build = os.path.abspath(os.path.join(os.path.dirname(peer), "..", ".."))
    env = lab.env_vars()
    del env["MDP_ENV_SYS"]
    out = os.path.join(lab.root, "take")
    r = subprocess.run([sys.executable, SUITE_PY, "quick", build, build, "--no-build", "--only", "rr-64,oneway-4k", "--rounds", "2", "--out", out],
                       env=env, capture_output=True, text=True, timeout=600)
    check(r.returncode in (0, 1, 2), "a take of two points of a real build against itself (exit %d): %s" % (r.returncode, r.stdout[-800:] + r.stderr[-800:]))
    for side in "ab":
        n = sum(1 for sweep in os.listdir(os.path.join(out, side)) for d in os.listdir(os.path.join(out, side, sweep)) if os.path.exists(os.path.join(out, side, sweep, d, "run.json")))
        check(n == 4, "side %s has 2 points x 2 rounds of run records, got %d" % (side, n))
    # a run beside other tests of the gate may be left out as noisy (exit 2, no counted run): the structure is what is held
    check(os.path.exists(os.path.join(out, q.PAGE)) and "# Quick set: A/B" in r.stdout, "the page is written and printed")
    with open(os.path.join(out, q.FILE)) as f:
        d = json.load(f)
    check([p["order"] for p in d["takes"][0]["pairs"]] == ["ab", "ba", "ba", "ab"] and d["a"]["address"] == d["b"]["address"], "quick.json holds the pairs and their order")


def main():
    peer = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
    if len(os.sched_getaffinity(0)) < 3:
        print("SKIPPED: the runner's tests need at least 3 CPUs, this host has %d" % len(os.sched_getaffinity(0)))
        return 77
    with tempfile.TemporaryDirectory(prefix="test-quick-") as tmp:
        test_set()
        test_datagram_sizes_set()
        test_report(tmp)
        test_dry_run(tmp)
        if peer:
            test_real(tmp, peer)
    failures.extend(tr.failures)
    if failures:
        print("test_quick: %d of %d checks FAILED" % (len(failures), tab.checks[0]))
        return 1
    print("test_quick: ok (%d checks)" % tab.checks[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
