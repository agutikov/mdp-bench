#!/usr/bin/env python3
"""record.py SWEEP VALUE --role ROLE --peer MDP_PEER [--skip N] [--limit N] [--out DIR] [-- OPTION of run.py...]

Records one input of the microbenchmarks: runs the point VALUE of the sweep SWEEP once, quick, with the benchmark runner
(its own command lines, tools/bench/run.py) while trace_tap.c is preloaded, and writes what the process in role ROLE (the
name of its summary file: req, resp, send, recv, ...) handed to and got from the kernel, after the first --skip lines, as
a trace of at most --limit lines (harness.h) SWEEP.VALUE.ROLE.trace in DIR (default tools/microbench/inputs). The header names the point, the
role, the build and the power state. Recording is no measurement.
"""
import argparse
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
from lib import ab, sides  # noqa: E402


class RecordError(Exception):
    pass


def trace_of(directory, role):
    """(lines, block size) of the process whose --json file is ROLE.json."""
    found = []
    for name in sorted(os.listdir(directory)):
        with open(os.path.join(directory, name)) as f:
            text = f.read().splitlines()
        if text and text[0].startswith("# argv ") and re.search(r"--json \S*/%s\.json( |$)" % re.escape(role), text[0]):
            found.append(text)
    if len(found) != 1:
        raise RecordError("%d traced processes have the role %r" % (len(found), role))
    lines = [l for l in found[0] if l and not l.startswith("#")]
    block = [int(l.split()[2]) for l in found[0] if l.startswith("# observed_block_size ")]
    if not block:
        raise RecordError("the trace of %s does not end: the process was killed" % role)
    return lines, block[0]


def record(sweep, value, role, peer, skip, limit, out, runner_options=()):
    build = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(peer))))
    with tempfile.TemporaryDirectory(prefix="mdp-trace-") as tmp:
        tap = os.path.join(tmp, "trace_tap.so")
        subprocess.run(["cc", "-O2", "-Wall", "-Werror", "-shared", "-fPIC", "-o", tap, os.path.join(HERE, "trace_tap.c"), "-ldl", "-lpthread"], check=True)
        traces = os.path.join(tmp, "traces")
        os.mkdir(traces)
        env = dict(os.environ, LD_PRELOAD=tap, MDP_TRACE_DIR=traces, MDP_TRACE_SKIP=str(skip), MDP_TRACE_LIMIT=str(limit))
        argv = [sys.executable, os.path.join(ROOT, "tools", "bench", "run.py"), sweep, "--only", "value=" + value, "--only", "variant=unoptimized",
                "--quick", "--no-record", "--peer", os.path.abspath(peer), "--runs-dir", os.path.join(tmp, "runs")] + list(runner_options)
        r = subprocess.run(argv, env=env, capture_output=True, text=True, timeout=600)
        if r.returncode != 0:
            raise RecordError("the run failed (exit %d):\n%s" % (r.returncode, (r.stdout + r.stderr)[-3000:]))
        lines, block = trace_of(traces, role)
    if len(lines) < limit:
        raise RecordError("only %d lines after the %d skipped, %d wanted: a smaller --skip or --limit" % (len(lines), skip, limit))
    try:
        side = sides.Side(build)
        built = sides.describe(side.identity("peer"))
    except sides.SideError:
        built = "unknown build"
    state = ab.host_state(sorted(os.sched_getaffinity(0)))
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "%s.%s.%s.trace" % (sweep, value, role))
    with open(path, "w") as f:
        f.write("# microbench-trace 1\n")
        f.write("# sweep %s value %s role %s\n" % (sweep, value, role))
        f.write("# recorded by tools/microbench/record.py after %d lines; build %s; %s\n" % (skip, built, "orientation only" if state["orientation_only"] else "result state"))
        f.write("# block_size %d\n" % block)
        f.write("\n".join(lines) + "\n")
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("sweep")
    ap.add_argument("value")
    ap.add_argument("--role", required=True)
    ap.add_argument("--peer", required=True)
    ap.add_argument("--skip", type=int, default=20000)
    ap.add_argument("--limit", type=int, default=8000)
    ap.add_argument("--out", default=os.path.join(HERE, "inputs"))
    argv = sys.argv[1:] if argv is None else list(argv)
    more = []
    if "--" in argv:
        argv, more = argv[:argv.index("--")], argv[argv.index("--") + 1:]
    a = ap.parse_args(argv)
    try:
        print(record(a.sweep, a.value, a.role, a.peer, a.skip, a.limit, a.out, more))
    except (RecordError, OSError, subprocess.SubprocessError) as e:
        print("record.py: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
