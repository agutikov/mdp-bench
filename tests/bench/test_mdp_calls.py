#!/usr/bin/env python3
"""test_mdp_calls.py MDP_CALLS: mdp_calls (docs/raw-programs.md) on counted runs. No timing is read.

Every way of sending, learning the outcome and receiving ends with every message delivered exactly once; a run in which the
library may not send again and datagrams are dropped says that it does not. And mdp_calls covers the library's whole
interface: every public member function of mdp::context (include/mdp/context.h of the tree of mdp) is on the data path of a
traffic run or timed by --idle, and it names no function that the header does not have. A function the library gains fails
this test until it is measured.
"""
import json
import os
import re
import subprocess
import sys

PROGRAM = sys.argv[1]
HEADER = os.path.join(os.environ["MDP_SOURCE"], "include", "mdp", "context.h")
failures = []

CASES = [
    "",
    "--send batch",
    "--send list",
    "--done events-poll",
    "--done state",
    "--done states",
    "--recv poll",
    "--recv one",
    "--filter",
    "--config message_trace_capacity=4096;checksum=crc32c",
    "--snapshot-ms 1",
    "--send batch --done states --recv poll --window 100",
    "--consume-ns 2000 --window 2000 --config max_rx_queue=256",
    "--drop 100",
]


def check(name, ok, detail=""):
    if not ok:
        failures.append("%s %s" % (name, detail))


def declared():
    """The public member functions of class context as "name(parameter names)"."""
    with open(HEADER, encoding="utf8") as f:
        text = f.read()
    body = text[text.index("class context\n"):]
    body = body[body.index("public:") + len("public:"):body.index("private:")]
    body = re.sub(r"/\*.*?\*/", " ", body, flags=re.S)
    body = re.sub(r"//[^\n]*", " ", body)
    out = set()
    for statement in body.split(";"):
        statement = " ".join(statement.split())
        if not statement or "= delete" in statement or "(" not in statement:
            continue
        head, rest = statement.split("(", 1)
        name = head.split()[-1]
        depth, parameters, current = 0, [], ""
        for c in rest:
            if c in "(<{":
                depth += 1
            elif c in ")>}":
                if c == ")" and depth == 0:
                    break
                depth -= 1
            if c == "," and depth == 0:
                parameters.append(current)
                current = ""
            else:
                current += c
        parameters.append(current)
        names = [p.split("=")[0].split()[-1] for p in parameters if p.strip()]
        out.add("%s(%s)" % (name, ", ".join(names)))
    return out


def run(args):
    r = subprocess.run([PROGRAM] + args, capture_output=True, text=True, timeout=240)
    try:
        return r.returncode, json.loads(r.stdout)
    except ValueError:
        failures.append("%r: no document, exit status %d: %s" % (args, r.returncode, r.stderr[-300:]))
        return r.returncode, None


measured = set()
for case in CASES:
    code, doc = run(["--count", "5000"] + case.split())
    if doc is None:
        continue
    a = doc["accounting"]
    check("%r: every message once" % case, code == 0 and a["all_once"], "exit %d %s" % (code, a))
    check("%r: counts" % case, a["sent"] == a["delivered"] == a["completed"] == 5000 and not any(
        a[k] for k in ("missing", "repeated", "foreign", "damaged", "ended_not_delivered")), str(a))
    measured |= set(doc["functions"].split("|"))
    r = doc["repair"]
    check("%r: repair counts" % case, (r["injected"] > 0) == ("--drop" in case) and (r["injected"] == 0 or r["resent"] >= r["injected"]), str(r))

code, doc = run(["--count", "2000", "--drop", "10", "--config", "retransmission_retry_limit=0;packet_retransmission_timeout=20ms"])
if doc:
    a = doc["accounting"]
    check("loss without retransmission is not all once", code == 1 and not a["all_once"] and a["missing"] > 0
          and a["ended_not_delivered"] > 0, "exit %d %s" % (code, a))

code, doc = run(["--idle", "--count", "100"])
if doc:
    check("--idle ends", code == 0, str(code))
    measured |= {row["function"] for row in doc["calls"].values()}

functions = declared()
check("the header was read", len(functions) > 20, str(sorted(functions)))
check("every function of context.h is measured", not functions - measured, str(sorted(functions - measured)))
check("only functions of context.h are named", not measured - functions, str(sorted(measured - functions)))

for f in failures:
    print("FAILED " + f)
print("mdp_calls: %d functions, %d failures" % (len(functions), len(failures)))
sys.exit(1 if failures else 0)
