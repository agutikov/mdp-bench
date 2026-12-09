#!/usr/bin/env python3
"""test_mdp_calls.py MDP_CALLS: mdp_calls (docs/raw-programs.md) on counted runs. No timing is read.

Every way of sending, learning the outcome and receiving ends with every message delivered exactly once; a run in which the
library may not send again and datagrams are dropped says that it does not. And mdp_calls covers the library's whole
interface: every public member function of mdp::context (include/mdp/context.h of the tree of mdp), of mdp::batch_sender
and of mdp::batch_receiver (include/mdp/batch.h) is on the data path of a traffic run or timed by --idle, and it names no
function that the headers do not have. A function the library gains fails this test until it is measured. (Of the batch
classes the constructors, which only the library calls, and the move assignment are not functions of the interface.)
"""
import json
import os
import re
import subprocess
import sys

PROGRAM = sys.argv[1]
HEADERS = os.path.join(os.environ["MDP_SOURCE"], "include", "mdp")
# (the header, the class, what its functions are called by here)
CLASSES = [("context.h", "context", ""), ("batch.h", "batch_sender", "batch_sender::"), ("batch.h", "batch_receiver", "batch_receiver::"),
           ("batch.h", "message_claim", "message_claim::")]
FREE = [("batch.h", "linearize")]  # the free functions of the interface (those of config.h are setup)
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
    "--send claim",
    "--recv take",
    "--send claim --recv take",
    "--send claim --recv take --window 100",
    "--send claim --recv take --consume-ns 2000 --window 2000 --config max_rx_queue=256",
    "--send claim --recv take --drop 100",
    "--send claim-message --recv take --size 8192 --block 1024 --window 64",
    "--send claim-message --recv take-linearize --size 65536 --window 64",
    "--send one --recv take-linearize --size 65536 --window 64",
    "--send claim-message --recv take --size 1048576 --window 8 --drop 100",
]


def check(name, ok, detail=""):
    if not ok:
        failures.append("%s %s" % (name, detail))


def parameter_names(rest):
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
    return [p.split("=")[0].split()[-1] for p in parameters if p.strip()]


def statements_of(body):
    body = re.sub(r"/\*.*?\*/", " ", body, flags=re.S)
    body = re.sub(r"//[^\n]*", " ", body)
    for statement in body.split(";"):
        statement = " ".join(statement.split())
        if statement and "= delete" not in statement and "(" in statement:
            yield statement


def declared(header, cls, prefix):
    """The public member functions of class `cls` as "name(parameter names)", after `prefix`; a conversion operator is "operator bool"."""
    with open(os.path.join(HEADERS, header), encoding="utf8") as f:
        text = f.read()
    body = text[text.index("class %s\n" % cls):]
    body = body[body.index("public:") + len("public:"):body.index("private:")]
    out = set()
    for statement in statements_of(body):
        head, rest = statement.split("(", 1)
        tokens = head.split()
        name = "operator " + tokens[-1] if len(tokens) > 1 and tokens[-2] == "operator" else tokens[-1]
        if prefix and (name == cls or (name.startswith("operator") and name.endswith("="))):
            continue
        out.add("%s%s(%s)" % (prefix, name, ", ".join(parameter_names(rest))))
    return out


def free_functions():
    out = set()
    for header, name in FREE:
        with open(os.path.join(HEADERS, header), encoding="utf8") as f:
            text = re.sub(r"/\*.*?\*/", " ", f.read(), flags=re.S)
        found = [st for st in statements_of(text) if re.search(r"(^|\s)%s\(" % name, st) and not st.startswith("class ") and "{" not in st.split("(")[0]]
        out.add("%s(%s)" % (name, ", ".join(parameter_names(found[0].split("(", 1)[1]))))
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
    c = doc["copies_bytes_per_message"]
    size = doc["config"]["message_bytes"]
    if "claim-message" in case or "claim " in case + " ":
        check("%r: no copy on the send side" % case, c["in"] == 0, str(c))
    if "take" in case:
        check("%r: one placement copy, none out" % case, c["out"] == 0 and c["placed"] >= size, str(c))
    if "take-linearize" in case:
        check("%r: linearize copies the message once" % case, c["linearized"] == size, str(c))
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

functions = set()
for header, cls, prefix in CLASSES:
    of_class = declared(header, cls, prefix)
    check("%s was read from %s" % (cls, header), len(of_class) > (20 if cls == "context" else 2 if cls != "message_claim" else 1), str(sorted(of_class)))
    functions |= of_class
functions |= free_functions()
check("every function of the interface is measured", not functions - measured, str(sorted(functions - measured)))
check("only functions of the interface are named", not measured - functions, str(sorted(measured - functions)))

for f in failures:
    print("FAILED " + f)
print("mdp_calls: %d functions, %d failures" % (len(functions), len(failures)))
sys.exit(1 if failures else 0)
