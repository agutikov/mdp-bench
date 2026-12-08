#!/usr/bin/env python3
"""test_raw_mdp.py RAW_MDP: the delivery accounting of raw_mdp (docs/raw-programs.md), on counted runs. No timing is read.

A run says all_once only when every id sent reached the consumer exactly once: asserted over the forms and the switches, and
under injected loss repaired by the timer and by early retransmission. The accounting is held to be able to say no: codec only
repairs nothing, so under injected loss it has to report exactly the injected datagrams as missing.
"""
import json
import subprocess
import sys

PROGRAM = sys.argv[1]
failures = []

CASES = [
    "",
    "--form threads",
    "--form threads --split-tx --split-rx",
    "--form threads --heap --lock --events --fill full --tx-copy --rx-copy",
    "--form threads --events-batch --idle sleep",
    "--clock datagram --stats datagram --heap --lock --events --checksum --fill full --tx-copy",
    "--rx-view --segments 8 --calls 1 --flight 256 --span 1024 --announce 128 --conf-min 32",
    "--form threads --consume-ns 200 --slow hold --ring 1024",
]
LOSSY = [
    "--drop 100 --rto-ms 20",
    "--drop 100 --early 64",
    "--form threads --drop 50 --early 64",
    "--form threads --consume-ns 200 --slow drop --ring 1024 --rto-ms 20",
]


def check(name, ok, detail=""):
    if not ok:
        failures.append("%s %s" % (name, detail))


def run(args, count=20000):
    argv = [PROGRAM, "--count", str(count)] + args.split()
    r = subprocess.run(argv, capture_output=True, text=True, timeout=240)
    try:
        return r.returncode, json.loads(r.stdout)
    except ValueError:
        failures.append("%r: no document, exit status %d: %s" % (args, r.returncode, r.stderr[-300:]))
        return r.returncode, None


def exactly_once(args):
    code, doc = run(args)
    if doc is None:
        return None
    a = doc["accounting"]
    check("%r: every id once" % args, code == 0 and a["checked"] and a["all_once"], "exit %d %s" % (code, a))
    check("%r: counts" % args, a["sent"] == 20000 and a["delivered"] == 20000 and not any(
        a[k] for k in ("missing", "repeated", "foreign", "damaged", "timed_out")), str(a))
    return doc


for case in CASES:
    exactly_once(case)
for case in LOSSY:
    doc = exactly_once(case)
    if doc and "--drop" in case:
        loss = doc["loss"]
        check("%r: loss was injected and repaired" % case,
              loss["injected"] > 0 and loss["resent_by_timer"] + loss["resent_early"] >= loss["injected"], str(loss))
    if doc and "--early" in case:
        check("%r: repaired early" % case, doc["loss"]["resent_early"] > 0, str(doc["loss"]))

code, doc = run("--protocol off --drop 10", count=1000)
if doc:
    a = doc["accounting"]
    check("codec only under loss is not all once", not a["all_once"] and not a["checked"], str(a))
    check("codec only under loss: the injected datagrams are the missing ones",
          a["missing"] == doc["loss"]["injected"] == 100 and a["delivered"] == 900, "%s %s" % (a, doc["loss"]))

r = subprocess.run([PROGRAM, "--protocol", "off", "--form", "threads"], capture_output=True, text=True, timeout=60)
check("codec only with application threads is refused", r.returncode == 2, str(r.returncode))

for f in failures:
    print("FAILED " + f)
print("raw_mdp: %d failures" % len(failures))
sys.exit(1 if failures else 0)
