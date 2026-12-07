#!/usr/bin/env python3
"""test_operating_point.py: `tools/bench/operating_point.py` reads the run folders of a take (two runs of one point, one per side) and prints, per
point, the medians the page names: datagrams per call, calls a second, the busy share of the library threads over the observed seconds, the
gauges after the first 2.5 s of the series, and the socket drops. The runs here are written by the test: nothing is run."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
TOOL = os.path.join(ROOT, "tools", "bench", "operating_point.py")

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def peer(name, recv_calls, recv_dgrams, recv_cpu, rate):
    return {"name": name,
            "summary": {"primary_value": rate,
                        "stats": {"io": {"recvmmsg_calls": recv_calls, "recvmmsg_datagrams": recv_dgrams, "sendmmsg_calls": 10, "sendmmsg_datagrams": 30},
                                  "counters": {"retransmissions_data": 7}}},
            "collectors": {"process": {"observed_s": 10.0,
                                       "threads": [{"name": "mdp-recv", "cpu_s": recv_cpu}, {"name": "mdp-send", "cpu_s": 2.0},
                                                   {"name": "peer-rx", "cpu_s": 1.0}]},
                           "sockets": {"available": True, "drops": 5}}}


def write_run(folder, calls, cpu):
    os.makedirs(folder)
    record = {"bench": {"sweep": "msgsize_iops"}, "peers": [peer("req", 100, 100, 1.0, 1000.0), peer("resp", calls, 100 * 10, cpu, 2000.0)]}
    with open(os.path.join(folder, "run.json"), "w") as f:
        json.dump(record, f)
    with open(os.path.join(folder, "commands.txt"), "w") as f:
        f.write("mdp_peer --consume-only\n")
    with open(os.path.join(folder, "series.csv"), "w") as f:
        f.write("run_peer,t_ms,scope,pending_transmissions,pending_confirmations,delivery_queue_length\n")
        for t, v in ((0, 999), (1000, 999), (3000, 10), (4000, 30)):  # the first 2.5 s are not read
            f.write("resp,%d,instance,%d,%d,%d\n" % (t, v, v, v))


def main():
    with tempfile.TemporaryDirectory(prefix="test-operating-point-") as tmp:
        write_run(os.path.join(tmp, "a", "msgsize_iops", "run1"), calls=50, cpu=5.0)
        write_run(os.path.join(tmp, "b", "msgsize_iops", "run1"), calls=100, cpu=4.0)
        out = subprocess.run([sys.executable, TOOL, tmp], capture_output=True, text=True)
        check(out.returncode == 0, "exit status 0: " + out.stderr)
        text = out.stdout
        check("### oneway-4k-consume (1 and 1 runs)" in text, "the point is named by the sweep and --consume-only: " + text[:200])
        check("| datagrams per recvmmsg | resp | 20 | 10 |" in text, "20 and 10 datagrams a call at 50 and 100 calls of 1000: " + text)
        check("| recvmmsg calls a second | resp | 5 | 10 |" in text, "calls a second over the 10 observed seconds")
        check("| mdp-recv busy | resp | 0.5 | 0.4 |" in text, "busy share is CPU seconds over observed seconds")
        check("| pending confirmations, mean | resp | 20 | 20 |" in text, "mean of the gauges after the first 2.5 s only")
        check("| pending confirmations, largest | resp | 30 | 30 |" in text, "largest of the gauges after the first 2.5 s only")
        check("| kernel drops | resp | 5 | 5 |" in text, "drops of the socket")
        check("### oneway-4k (" not in text, "a point with no run is not printed")
    print("test_operating_point: %s" % ("FAILED" if failures else "ok"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
