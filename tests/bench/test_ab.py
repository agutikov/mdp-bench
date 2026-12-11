#!/usr/bin/env python3
"""test_ab.py [MDP_PEER] [--write]

The interleaved A/B take of two builds (run.py --ab, tools/bench/lib/ab.py) and its report (report.py --ab,
tools/bench/lib/ab_report.py). No assertion reads a clock or the speed of the machine.

  * the order within a pair flips with the repeat plus the number of the point;
  * orchestration, with the stand-in peer in two made-up builds: every pair is run on both builds back to back in its order,
    ab.json says which sides, which runs and which host state, a second invocation skips complete pairs, a pair with one run
    gone is taken again as a pair, a directory of another pair of builds and flags that name a third program are refused;
  * the report, on synthetic records with numbers computed by hand: ratios of medians, pair ratios, the class bound, the
    histogram bound of a round-trip percentile, the keep threshold of an orientation-only take, a verdict that fails on one
    side only, the exit statuses; the whole page equals tests/bench/fixtures/ab_report.md (--write makes it again);
  * with MDP_PEER: a quick take of its build against itself on the loopback gives records on both sides and a page.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (HERE, os.path.join(ROOT, "tools", "bench"), os.path.join(ROOT, "tools")):
    sys.path.insert(0, p)
import make_report_fixtures as fx  # noqa: E402
import test_runner as tr  # noqa: E402  (the stand-in peer's lab: fake environment, fake /sys)
from lib import ab  # noqa: E402

REPORT_PY = os.path.join(ROOT, "tools", "bench", "report.py")
EXPECTED = os.path.join(HERE, "fixtures", "ab_report.md")

failures = []
checks = [0]


def check(cond, what):
    checks[0] += 1
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def git(repo, *args):
    return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-C", repo] + list(args),
                          check=True, capture_output=True, text=True).stdout.strip()


def repository(path, text):
    os.makedirs(path)
    git(path, "init", "-q")
    with open(os.path.join(path, "a.txt"), "w") as f:
        f.write(text + "\n")
    git(path, "add", "a.txt")
    git(path, "commit", "-q", "-m", text)
    return git(path, "rev-parse", "HEAD")


def fake_build(tmp, name):
    """(build folder, mdp commit, bench commit): what lib/sides.py reads, with the stand-in peer as the program."""
    lib, bench = os.path.join(tmp, name + "-mdp"), os.path.join(tmp, name + "-bench")
    commits = repository(lib, "library of " + name), repository(bench, "peer of " + name)
    build = os.path.join(bench, "build", "fake")
    os.makedirs(os.path.join(build, "meson-info"))
    os.makedirs(os.path.join(build, "src", "peer"))
    with open(os.path.join(build, "meson-info", "meson-info.json"), "w") as f:
        json.dump({"directories": {"source": bench}}, f)
    with open(os.path.join(build, "mdp.json"), "w") as f:
        json.dump({"source": lib, "build": ""}, f)
    os.symlink(tr.FAKE, os.path.join(build, "src", "peer", "mdp_peer"))
    return (build,) + commits


def test_order():
    got = [[ab.order_of(point, repeat) for repeat in (1, 2, 3, 4)] for point in (0, 1)]
    check(got == [["ab", "ba", "ab", "ba"], ["ba", "ab", "ba", "ab"]], "the order flips with the repeat plus the point: %s" % got)


def test_take(tmp):
    lab = tr.fresh(tmp, "take")
    a, a_mdp, a_bench = fake_build(lab.root, "first")
    b, b_mdp, b_bench = fake_build(lab.root, "second")

    def run(*more, sides=(a, b)):
        argv = [sys.executable, tr.RUN_PY, lab.sweep, "--ab", sides[0], sides[1], "--no-record", "--no-build", "--runs-dir", lab.runs,
                "--env-dir", lab.env, "--grace", "6", "--noise-seconds", "0.05"] + list(more)
        return subprocess.run(argv, env=lab.env_vars(FAKE_SECONDS="0.1"), capture_output=True, text=True, timeout=180)

    def document():
        with open(os.path.join(lab.runs, "ab.json")) as f:
            return json.load(f)

    r = run("--dry-run")
    check(r.returncode == 0 and r.stdout.count(" order ab:") == 3 and r.stdout.count(" order ba:") == 3 and not lab.starts() and
          not os.path.exists(os.path.join(lab.runs, "ab.json")), "--dry-run prints the pairs and their order and starts nothing: " + r.stdout[-600:] + r.stderr[-300:])
    r = run()
    check(r.returncode == 0, "a take of the stand-in peer runs to the end (exit %d): %s" % (r.returncode, r.stdout[-600:] + r.stderr[-600:]))
    starts = lab.starts()
    check(len(starts) == 24, "6 pairs x 2 sides x 2 processes, got %d" % len(starts))
    with open(lab.log) as f:
        bins = ["a" if "first-bench" in line else "b" for line in f]
    order = "".join(bins[::2])
    check(order == "abbabaababba", "the sides of the runs in the order of the pairs: %s" % order)
    keys = [(s["args"].split("--outstanding ")[1].split()[0], s["args"].split("--seed ")[1].split()[0]) for s in starts if s["role"] == "req"]
    check(keys[0::2] == keys[1::2] == [("1", "1"), ("2", "1"), ("1", "2"), ("2", "2"), ("1", "3"), ("2", "3")], "both runs of a pair are one point and repeat: %s" % keys)
    d = document()
    check(d["schema"] == 1 and (d["a"]["mdp"], d["a"]["bench"], d["b"]["mdp"], d["b"]["bench"]) == (a_mdp, a_bench, b_mdp, b_bench) and not d["a"]["dirty"],
          "ab.json names the commits of both sides: %s %s" % (d["a"], d["b"]))
    take = d["takes"][0]
    check([p["order"] for p in take["pairs"]] == ["ab", "ba", "ba", "ab", "ab", "ba"], "ab.json keeps the order of every pair: %s" % take["pairs"])
    check(take["state_before"]["ac_online"] is True and take["state_before"]["platform_profile"] == "performance" and take["state_before"]["orientation_only"] is False
          and take["state_after"]["governor"] and take["command"][0] == "tools/bench/run.py", "the take records the host state before and after and its command: %s" % take)
    for side in "ab":
        runs = sorted(os.listdir(os.path.join(lab.runs, side, "fake_sweep")))
        check(len(runs) == 6 and sorted(p[side] for p in take["pairs"]) == runs, "side %s has the 6 runs ab.json names: %s" % (side, runs))
    with open(os.path.join(lab.runs, "a", "fake_sweep", take["pairs"][0]["a"], "bench.json")) as f:
        check(json.load(f)["variant"] == "unoptimized", "the runs are the library's variant")
    r = run()
    check(r.returncode == 0 and len(lab.starts()) == 24 and r.stdout.count("pair skipped") == 6 and len(document()["takes"]) == 2 and document()["takes"][1]["pairs"] == [],
          "complete pairs are skipped: " + r.stdout[-400:])
    gone = take["pairs"][2]
    shutil.rmtree(os.path.join(lab.runs, "b", "fake_sweep", gone["b"]))
    r = run()
    check(r.returncode == 0 and len(lab.starts()) == 28 and document()["takes"][2]["pairs"] == [gone], "a pair with one run gone is taken again as a pair: " + r.stdout[-400:])
    r = run(sides=(b, a))
    check(r.returncode == 2 and "another pair of builds" in r.stderr and len(lab.starts()) == 28, "a directory of another pair is refused (exit %d): %s" % (r.returncode, r.stderr))
    for more, why in ((["--peer", tr.FAKE], "--peer"), (["--settle", "x.json"], "--settle"), (["--parallel", "2", "--quick"], "--parallel")):
        r = run(*more)
        check(r.returncode == 2 and why in r.stderr, "--ab is not taken with %s (exit %d): %s" % (why, r.returncode, r.stderr))
    r = subprocess.run([sys.executable, tr.RUN_PY, lab.sweep, "--ab", a, b, "--no-build"], env=lab.env_vars(), capture_output=True, text=True)
    check(r.returncode == 2 and "--runs-dir" in r.stderr, "--ab needs a directory of its own: " + r.stderr)


# ------------------------------------------------------------------------------------------------------------------ report
NOISE = {"schema": 1, "state": "synthetic: made up", "method": "made up", "source": "test_ab.py",
         "classes": {"reqresp": {"bound_percent": 6.0}, "iops": {"bound_percent": 6.0}, "bulk": {"bound_percent": 5.0}}, "points": []}
SIDE = {"a": "a" * 40, "b": "b" * 40}
STATE = {"ac_online": True, "platform_profile": "performance", "governor": {"powersave": 4}, "orientation_only": True,
         "reasons": ["governor is powersave on the run's CPUs, not performance"], "load_average": [0.2, 0.5, 0.9]}


def write_take(directory, points, failed=(), missing=()):
    """An A/B directory of synthetic records. `points`: (sweep, class, parameter, value, size, pattern, {side: [(rate, p99)] per repeat})."""
    pairs = []
    for sweep, klass, param, value, size, pattern, sides in points:
        for k in range(1, len(sides["a"]) + 1):
            ids = {}
            for side in "ab":
                rate, p99 = sides[side][k - 1]
                rtt = (5000.0, p99, 20000.0) if pattern == "reqresp" else (0, 0, 0)
                rid, bench, record = fx.run_record(sweep, klass, "unoptimized", param, value, k, rate, size, rtt, 2000.0, performance=False, pattern=pattern,
                                                   commit=SIDE[side], failed=["integrity"] if (sweep, value, side, k) in failed else ())
                ids[side] = rid
                if (sweep, value, side, k) not in missing:
                    fx.write_run(os.path.join(directory, side), sweep, rid, bench, record)
            pairs.append({"sweep": sweep, "value": value, "repeat": k, "order": ab.order_of(0, k), "a": ids["a"], "b": ids["b"]})
    doc = {"schema": 1, "takes": [{"command": ["tools/bench/run.py", "msgsize_iops", "--ab", "A", "B", "--runs-dir", "take"], "tools": "t",
                                   "state_before": STATE, "state_after": STATE, "pairs": pairs}]}
    for side in "ab":
        doc[side] = {"name": side, "mdp": SIDE[side], "bench": "c" * 40, "dirty": False, "address": SIDE[side]}
    ab.save(directory, doc)


def rates(a, b, p99_a=None, p99_b=None):
    return {"a": list(zip(a, p99_a or [0] * len(a))), "b": list(zip(b, p99_b or [0] * len(b)))}


IOPS_64 = ("msgsize_iops", "iops", "size", 64, 64, "uni",
           rates([400000, 404000, 396000, 402000, 398000], [430000, 436000, 424000, 433000, 427000]))
RTT_1024 = ("reqresp_outstanding_mtu9000", "reqresp", "outstanding", 1024, 4096, "reqresp",
            rates([60000] * 5, [60000] * 5, [9437] * 5, [9437, 10486, 10486, 10486, 10486]))
WORSE_1 = ("reqresp_outstanding_mtu9000", "reqresp", "outstanding", 1, 4096, "reqresp",
           rates([60000] * 5, [50000] * 5, [64] * 5, [64] * 5))
SAME = ("msgsize_iops", "iops", "size", 128, 128, "uni", rates([300000, 303000, 297000], [303000, 306000, 300000]))


def report(directory, noise, *more):
    return subprocess.run([sys.executable, REPORT_PY, "--ab", directory, "--noise", noise] + list(more), capture_output=True, text=True, timeout=60)


def test_report(tmp, write):
    noise = os.path.join(tmp, "noise.json")
    with open(noise, "w") as f:
        json.dump(NOISE, f)
    take = os.path.join(tmp, "take")
    write_take(take, [IOPS_64, RTT_1024, WORSE_1], failed={("reqresp_outstanding_mtu9000", 1, "b", 3)})
    r = report(take, noise, "--orientation")
    page = r.stdout
    check(r.returncode == 1, "a primary metric outside its bound: exit 1, got %d: %s" % (r.returncode, r.stderr))
    for line in (
            # medians 400000 and 430000; B/A of the pairs 424/396 = 1.0707 .. 436/404 = 1.0792; above 6 %, not above 2 x 6 %
            "| msgsize_iops 64B | messages_per_s | 400000 | 430000 | +7.5 % | 1.071 .. 1.079 | 6 % | better; not beyond the keep threshold 12 % (orientation only) |",
            # 10486 / 9437 = 1.1112: inside the 12.5 % of a histogram bucket although above the class's 6 %
            "| reqresp_outstanding_mtu9000 1024 | rtt_p99_us | 9437 | 10486 | +11.1 % | 1.000 .. 1.111 | 12.5 % | within |",
            "| reqresp_outstanding_mtu9000 1 | messages_per_s | 60000 | 50000 | -16.7 % | 0.833 .. 0.833 | 6 % | worse; beyond the keep threshold 12 % (orientation only) |",
            "* reqresp_outstanding_mtu9000 1: integrity fails on side b only",
            "3 points: primary metric within the bound at 1, outside at 2, no judgement at 0; 2 lines of other metrics outside their bounds; 1 runs left out; 1 verdicts that failed on one side only."):
        check(line in page, "the page holds %r" % line)
    if write:
        os.makedirs(os.path.dirname(EXPECTED), exist_ok=True)
        with open(EXPECTED, "w") as f:
            f.write(page)
    with open(EXPECTED) as f:
        check(f.read() == page, "the page equals tests/bench/fixtures/ab_report.md (test_ab.py --write makes it again)")
    out = os.path.join(tmp, "page.md")
    r = report(take, noise, "--orientation", "--out", out)
    with open(out) as f:
        check(f.read() == page, "--out writes the page")
    r = report(take, noise)
    check(r.returncode == 2 and "no counted run on side a and b" in r.stdout, "orientation-only runs are in no median without --orientation: exit %d" % r.returncode)

    same = os.path.join(tmp, "same")
    write_take(same, [SAME])
    r = report(same, noise, "--orientation")
    check(r.returncode == 0 and "primary metric within the bound at 1, outside at 0" in r.stdout, "every primary metric within: exit 0, got %d" % r.returncode)
    holed = os.path.join(tmp, "holed")
    write_take(holed, [SAME], missing={("msgsize_iops", 128, "b", 2)})
    r = report(holed, noise, "--orientation")
    check(r.returncode == 2 and "no run folder" in r.stdout, "a run ab.json names that is not there is damage: exit %d" % r.returncode)
    r = report(tmp, noise)
    check(r.returncode == 2 and "ab.json" in r.stderr, "a directory without ab.json is not a take: exit %d %s" % (r.returncode, r.stderr))
    with open(os.path.join(same, "ab.json"), "w") as f:
        f.write('{"schema": 1, "takes": []}\n')
    r = report(same, noise)
    check(r.returncode == 2 and "not shaped" in r.stderr, "a damaged ab.json is refused: exit %d %s" % (r.returncode, r.stderr))


def test_real(tmp, peer):
    lab = tr.fresh(tmp, "real")
    build = os.path.abspath(os.path.join(os.path.dirname(peer), "..", ".."))
    env = lab.env_vars()
    del env["MDP_ENV_SYS"]
    take = os.path.join(lab.root, "take")
    r = subprocess.run([sys.executable, tr.RUN_PY, "msgsize_iops", "--only", "value=64B", "--quick", "--ab", build, build, "--no-build", "--runs-dir", take,
                        "--env-dir", lab.env], env=env, capture_output=True, text=True, timeout=300)
    check(r.returncode == 0, "a quick take of a real build against itself (exit %d): %s" % (r.returncode, r.stdout[-800:] + r.stderr[-800:]))
    for side in "ab":
        found = [d for d in os.listdir(os.path.join(take, side, "msgsize_iops")) if os.path.exists(os.path.join(take, side, "msgsize_iops", d, "run.json"))]
        check(len(found) == 1, "side %s has one run record" % side)
    r = report(take, os.path.join(ROOT, "tools", "bench", "noise.json"), "--orientation")
    check(r.returncode in (0, 1, 2) and "msgsize_iops 64B" in r.stdout, "its page names the point (exit %d): %s" % (r.returncode, r.stdout[-600:] + r.stderr[-600:]))


def main():
    write = "--write" in sys.argv
    peer = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
    if len(os.sched_getaffinity(0)) < 3:
        print("SKIPPED: the runner's tests need at least 3 CPUs, this host has %d" % len(os.sched_getaffinity(0)))
        return 77
    with tempfile.TemporaryDirectory(prefix="test-ab-") as tmp:
        test_order()
        test_take(tmp)
        test_report(tmp, write)
        if peer:
            test_real(tmp, peer)
    failures.extend(tr.failures)
    if failures:
        print("test_ab: %d of %d checks FAILED" % (len(failures), checks[0]))
        return 1
    print("test_ab: ok (%d checks)" % checks[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
