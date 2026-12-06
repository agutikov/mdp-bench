#!/usr/bin/env python3
"""test_microbench.py BUILD_DIR: the microbenchmarks of tools/microbench as built, and the recorder of their inputs.

Every area: its candidates with the reference first, every candidate on every committed input gives the reference's answer
(and the same counts of allocations in a second run), one candidate measured prints records of the schema with the power
state as the fake /sys says it. record.py records a quick point of the build's mdp_peer into a trace the areas take (left
out in a sanitizer build: the tap is preloaded). The probes of `handoff` (threads, a ring, a socket): their own answers and one record of
each mode. No time is judged.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
for p in (os.path.join(HERE, "..", "bench"), os.path.join(ROOT, "tools", "bench")):
    sys.path.insert(0, p)
import test_runner as tr  # noqa: E402  (the fake /sys and environment of the runner's tests)

TOOLS = os.path.join(ROOT, "tools", "microbench")
INPUTS = os.path.join(TOOLS, "inputs")
AREAS = ("lookup", "peers", "confirm", "queue", "window", "alloc", "copy", "sync")

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def run(argv, env=None):
    return subprocess.run(argv, env=env, capture_output=True, text=True, timeout=600)


def test_inputs():
    names = sorted(n for n in os.listdir(INPUTS) if n.endswith(".trace"))
    check(len(names) >= 6, "committed inputs: %s" % names)
    for n in names:
        with open(os.path.join(INPUTS, n)) as f:
            head = [f.readline().split() for _ in range(4)]
        sweep, value, role = head[1][2], head[1][4], head[1][6]
        check(n == "%s.%s.%s.trace" % (sweep, value, role) and os.path.exists(os.path.join(ROOT, "tools", "bench", "sweeps", sweep + ".toml")),
              "%s names its sweep, value and role" % n)


def test_area(build, area, env):
    exe = os.path.join(build, "tools", "microbench", area)
    listed = run([exe, "--list"])
    names = [l.split()[0] for l in listed.stdout.splitlines()]
    check(listed.returncode == 0 and len(names) >= 2 and "(reference)" in listed.stdout.splitlines()[0], "%s --list: %s" % (area, listed.stdout))
    first = run([exe, "--check"])
    rows = [l.split() for l in first.stdout.splitlines()]
    check(first.returncode == 0 and rows and all(r[3] == "ok" for r in rows), "%s --check (exit %d): %s" % (area, first.returncode, first.stdout[-2000:] + first.stderr[-500:]))
    check({r[2] for r in rows} == set(names), "%s: every candidate was checked" % area)
    check(len({r[1] for r in rows}) >= 3, "%s has operations in at least 3 inputs" % area)
    check(run([exe, "--check"]).stdout == first.stdout, "%s: answers and allocation counts are the same in a second run" % area)
    allocations = {(r[1], r[2]): int(r[9]) for r in rows}
    if area in ("lookup", "confirm", "queue", "alloc"):
        of = "reqresp_loss.1.req.trace"
        check(allocations[(of, names[1] if area != "lookup" else "id_slots")] < allocations[(of, names[0])], "%s: the second shape allocates less than the reference: %s" % (area, allocations))
    one = run([exe, "--candidate", names[-1], "--input", os.path.join(INPUTS, "reqresp_loss.1.req.trace"), "--repeat", "2"], env)
    check(one.returncode == 0, "%s --candidate %s: %s" % (area, names[-1], one.stderr))
    if one.returncode == 0:
        d = json.loads(one.stdout)
        check(d["schema"] == "microbench/1" and d["area"] == area and d["candidate"] == names[-1] and d["reference"] == names[0] and d["answer_matches"] is True and
              len(d["repeats_ns"]) == 2 and d["operations"] > 0 and d["input"]["sweep"] == "reqresp_loss" and
              set(d["ns_per_operation"]) == {"median", "min", "max"} and "not an end-to-end effect" in d["note"], "%s: the record: %s" % (area, one.stdout))
        check(d["host"] == {"ac_online": True, "platform_profile": "performance", "governor": "performance", "label": "result"}, "%s: the power state: %s" % (area, d["host"]))


def test_handoff(build, env):
    """The probes of what a handoff between threads costs: their own answers, and the record each mode prints. No time is judged."""
    exe = os.path.join(build, "tools", "microbench", "handoff")
    r = run([exe, "--check"], env)
    rows = [l for l in r.stdout.splitlines() if l.rstrip().endswith(("ok", "FAILED"))]
    check(r.returncode == 0 and len(rows) >= 14 and all(l.rstrip().endswith("ok") for l in rows), "handoff --check (exit %d): %s" % (r.returncode, r.stdout[-1500:] + r.stderr[-500:]))
    runs = {"ring": ["ring", "--batch", "4", "--seconds", "1"],
            "paced": ["paced", "--batch", "2", "--period-us", "200", "--seconds", "1"],
            "drain": ["drain", "--layout", "two", "--rate", "20000", "--payload", "1024", "--seconds", "1", "--slots", "64"]}
    for mode, argv in runs.items():
        one = run([exe, *argv], env)
        check(one.returncode == 0, "handoff %s: %s" % (mode, one.stderr))
        if one.returncode == 0:
            d = json.loads(one.stdout)
            check(d["schema"] == "handoff/1" and d["mode"] == mode and "not an end-to-end effect" in d["note"], "handoff %s: the record: %s" % (mode, one.stdout))
            check(d["host"] == {"ac_online": True, "platform_profile": "performance", "governor": "performance", "label": "result"}, "handoff %s: the power state: %s" % (mode, d["host"]))
            if mode == "drain":
                check(d["gaps_lost"] == 0 and d["out_of_order"] == 0 and d["handled"] > 0 and d["latency"]["samples"] > 0, "handoff drain: nothing lost at a low rate: %s" % one.stdout)
            else:
                check(d["in_order"] is True and d["items"] > 0 and d["push_to_pop"]["samples"] > 0, "handoff %s: the items arrived in order: %s" % (mode, one.stdout))


def fake_sys(tmp):
    root = os.path.join(tmp, "sys")
    files = {"class/power_supply/AC/type": "Mains", "class/power_supply/AC/online": "1", "firmware/acpi/platform_profile": "performance"}
    files.update({"devices/system/cpu/cpu%d/cpufreq/scaling_governor" % c: "performance" for c in os.sched_getaffinity(0)})
    for rel, text in files.items():
        os.makedirs(os.path.dirname(os.path.join(root, rel)), exist_ok=True)
        with open(os.path.join(root, rel), "w") as f:
            f.write(text + "\n")
    return root


def sanitized(build):
    with open(os.path.join(build, "meson-info", "intro-buildoptions.json")) as f:
        return any(o["name"] == "b_sanitize" and o["value"] not in ("none", []) for o in json.load(f))


def test_record(build, tmp):
    out = os.path.join(tmp, "recorded")
    lab = tr.fresh(tmp, "record")
    env = lab.env_vars()
    del env["MDP_ENV_SYS"]  # the real CPUs, the stand-in environment scripts
    r = run([sys.executable, os.path.join(TOOLS, "record.py"), "msgsize_iops", "64B", "--role", "req", "--peer", os.path.join(build, "src", "peer", "mdp_peer"),
             "--skip", "100", "--limit", "500", "--out", out, "--", "--env-dir", lab.env], env)
    check(r.returncode == 0, "record.py (exit %d): %s" % (r.returncode, r.stderr[-1500:]))
    if r.returncode:
        return
    path = os.path.join(out, "msgsize_iops.64B.req.trace")
    with open(path) as f:
        lines = f.read().splitlines()
    data = [l for l in lines if not l.startswith("#")]
    check(lines[0] == "# microbench-trace 1" and len(data) == 500 and {l[0] for l in data} <= {"s", "r", "c"}, "the trace: %s" % lines[:8])
    r = run([os.path.join(build, "tools", "microbench", "lookup"), "--check", "--inputs", out])
    check(r.returncode == 0, "the areas take a recorded trace: " + r.stdout + r.stderr)


def main():
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    build = os.path.abspath(sys.argv[1])
    with tempfile.TemporaryDirectory(prefix="test-microbench-") as tmp:
        env = dict(os.environ, MDP_ENV_SYS=fake_sys(tmp))
        test_inputs()
        for area in AREAS:
            test_area(build, area, env)
        test_handoff(build, env)
        if not sanitized(build) and len(os.sched_getaffinity(0)) >= 3:
            test_record(build, tmp)
    failures.extend(tr.failures)
    if failures:
        print("test_microbench: %d FAILED" % len(failures))
        return 1
    print("test_microbench: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
