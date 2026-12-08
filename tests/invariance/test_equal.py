#!/usr/bin/env python3
"""test_equal.py BUILD_DIR [--mutations]: the invariance command (tools/invariance/equal.py). Sets, counts and verdicts only.

Without --mutations: how the driver's lines are read and compared, on made-up lines; a build compared with itself over a
part of the scenarios is equal; a missing build is "cannot run". With --mutations (BUILD_DIR is a mutation build, compared
with itself while the environment switches a deliberate defect on in the test side): the command says no, naming the
scenario.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "invariance"))
import equal  # noqa: E402

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def run(build, *more):
    return subprocess.run([sys.executable, os.path.join(ROOT, "tools", "invariance", "equal.py"), build, "--reference", build, "--no-build", "--quick"] + list(more),
                          capture_output=True, text=True, timeout=600)


LINES = """begin one
[a log line of the library]
same received 10
same delivered_digest abc
info retransmissions_data 3
end one ok
begin two
same received 9
problem 1 of 10 confirmed
end two failed
begin three
same received 1
"""


def test_reading():
    got = equal.parse_driver(LINES)
    check(got["one"] == {"same": {"received": "10", "delivered_digest": "abc"}, "info": {"retransmissions_data": "3"}, "problems": [], "end": "ok"}, "the lines of a scenario: %s" % got["one"])
    check(got["two"]["end"] == "failed" and got["two"]["problems"] == ["1 of 10 confirmed"] and got["three"]["end"] is None, "a failed and an unfinished scenario: %s" % got)
    check(equal.compare_api(got["one"], got["one"]) == [], "a scenario equals itself")
    older = equal.parse_driver("begin one\nsame delivered 10\nsame delivered_digest abc\nsame delivered_equals_confirmed 1\ninfo second_delivered_pending 2\nend one ok\n")
    check(older["one"]["same"] == {"received": "10", "delivered_digest": "abc", "received_equals_confirmed": "1"} and older["one"]["info"] == {"second_run_received_pending": "2"},
          "the names of an older driver are read as the current ones: %s" % older)
    other = dict(got["one"], same={"received": "10", "delivered_digest": "abd"}, info={"retransmissions_data": "900"})
    check(equal.compare_api(got["one"], other) == ["delivered_digest: reference abc, test abd"], "a digest that differs is a line, a count that depends on timing none: %s" %
          equal.compare_api(got["one"], other))
    check(equal.compare_api(got["one"], got["two"]) == ["test: 1 of 10 confirmed", "delivered_digest: reference abc, test None", "received: reference 10, test 9"],
          "a failed condition and what differs: %s" % equal.compare_api(got["one"], got["two"]))
    check(equal.compare_api(got["one"], None) == ["test: the scenario did not report"], "a scenario that is not there")
    check(equal.compare_api(got["three"], got["three"]) == ["reference: the scenario did not end", "test: the scenario did not end"], "a scenario that did not end")


def memory_run(status, detail):
    """What is compared of a made-up run of one peer with this memory verdict."""
    class Run:
        name, rc = "r", 0
        summary = dict({k: 0 for k in equal.FIELDS}, sources=[])
        doc = {"verdicts": {"bounded_memory": {"status": status, "detail": detail}}, "eligible": True}

    return equal.observed([Run()])


def test_memory_verdict():
    passed = memory_run("pass", "unexplained memory grows 0.00 MiB over the last third")
    short = memory_run("unavailable", "only 8 samples (9 needed): no growth is claimed")
    tail = memory_run("unavailable", "no progress over the last third of the run: no growth is claimed")
    check(equal.peer_differences(passed, tail) == [] and equal.peer_differences(short, tail) == [],
          "no samples in the last third is a short run too: %s %s" % (equal.peer_differences(passed, tail), equal.peer_differences(short, tail)))
    unreadable = memory_run("unavailable", "the resident memory was not readable (/proc/self/statm)")
    failed = memory_run("fail", "unexplained memory grows 20.00 MiB over the last third")
    check(equal.peer_differences(passed, short) == [] and equal.peer_differences(short, passed) == [],
          "a run too short for the memory verdict is not told from a pass: %s" % equal.peer_differences(passed, short))
    for a, b, what in ((passed, unreadable, "a verdict unavailable for another reason"), (passed, failed, "a failed verdict"), (short, failed, "a failed verdict beside a short run")):
        check([d[1] for d in equal.peer_differences(a, b)] == ["verdicts.bounded_memory"], "%s differs: %s" % (what, equal.peer_differences(a, b)))


def parts(build):
    with open(os.path.join(build, "meson-info", "intro-buildoptions.json")) as f:
        sanitize = any(o["name"] == "b_sanitize" and o["value"] not in ("none", []) for o in json.load(f))
    return ["--part", "peer,api" if sanitize else "wire,peer,api"]  # the datagram tap is preloaded: not beside a sanitizer runtime here


def test_self(build):
    wanted = "alone,uni-sizes,faults-mixed,loss-10%,restart-pending,stop-receiver"
    r = run(build, "--only", wanted, *parts(build))
    n = 6 if "wire" in parts(build)[1] else 5
    check(r.returncode == 0 and r.stdout.rstrip().endswith("invariance: equal") and r.stdout.count(" equal ") == n and "DIFFERS" not in r.stdout,
          "a build equals itself (exit %d): %s" % (r.returncode, r.stdout[-2000:] + r.stderr[-1000:]))
    # --test-config: a key of the test build reaches its peers and its driver; one no library knows stops both.
    r = run(build, "--part", "peer,api", "--only", "uni-sizes,dup-20%", "--test-config", "send_slots=64")
    check(r.returncode == 0 and "did not reach" not in r.stdout, "a build at another setting equals itself and the summaries show the key (exit %d): %s" % (r.returncode, r.stdout[-2000:] + r.stderr[-1000:]))
    r = run(build, "--part", "api", "--only", "dup-20%", "--test-config", "no_such_key=1")
    check(r.returncode == 1 and "no_such_key" in r.stdout, "the driver of the test build takes the keys (exit %d): %s" % (r.returncode, r.stdout[-2000:]))
    r = run(build, "--part", "peer", "--only", "uni-sizes", "--test-config", "no_such_key=1")
    check(r.returncode == 2 and "no_such_key" in r.stderr, "the peers of the test build take the keys (exit %d): %s" % (r.returncode, r.stderr[-1000:]))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "invariance", "equal.py"), build, "--reference", os.path.join(build, "no-such"), "--no-build"],
                       capture_output=True, text=True, timeout=60)
    check(r.returncode == 2 and "cannot run" in r.stderr, "a build that is not there: cannot run (exit %d): %s" % (r.returncode, r.stderr))


def test_mutations(build):
    for mutation, part, only, lines in (("skip_dedup", "peer,api", "faults-dup,dup-20%", ("api    dup-20%", "peer   faults-dup")),
                                        ("corrupt_after_crc", "peer", "uni-sizes", ("peer   uni-sizes",))):
        r = run(build, "--part", part, "--only", only, "--test-env", "MDP_MUTATION=" + mutation)
        said = [l for l in r.stdout.splitlines() if " DIFFERS " in l]
        check(r.returncode == 1 and "invariance: DIFFERS" in r.stdout and all(any(l.startswith(x) for l in said) for x in lines),
              "%s is told apart (exit %d): %s" % (mutation, r.returncode, r.stdout[-2000:] + r.stderr[-1000:]))
    r = run(build, "--part", "peer,api", "--only", "faults-dup,dup-20%")
    check(r.returncode == 0, "the mutation build with no mutation switched on equals itself (exit %d): %s" % (r.returncode, r.stdout[-2000:]))


def main():
    if len(sys.argv) < 2:
        print(__doc__, file=sys.stderr)
        return 2
    build = os.path.abspath(sys.argv[1])
    if "--mutations" in sys.argv:
        test_mutations(build)
    else:
        test_reading()
        test_memory_verdict()
        test_self(build)
    if failures:
        print("test_equal: %d FAILED" % len(failures))
        return 1
    print("test_equal: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
