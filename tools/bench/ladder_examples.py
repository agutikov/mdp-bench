#!/usr/bin/env python3
"""ladder_examples.py: the example programs of the library, run as they are, for the ladder (`ladder.py take --rungs e`).

The examples (`echo`, `stream`, `blockfile`) are built from a revision of the library (--examples-rev, default its HEAD) into a
folder of their own, and each case runs their programs against each other on the loopback, pinned: the receiving side (the
echo server, the stream sink, the blockfile server) on CPUs 2 and 4, the sending side on 6, 8 and for the blockfile client
10, 12, 14. A case gives what the program says of itself (messages or operations a second, latency, its own check) and what
the processes cost: the CPU time of every thread, read from /proc/PID/task/*/schedstat every 100 ms, over the window that
starts 1 s after the load and ends 1 s before it. The file of the blockfile server is on a tmpfs, checked before the run: no
drive is read or written. A case is taken `rounds` times; the document keeps every run.

The cases are the same for every side (the library as it was, as it is), so that a side reads against another.
"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))

LOCAL = "127.0.0.1"
SERVER_CPUS = "2,4"
CLIENT_CPUS = "6,8"
BLOCKFILE_CLIENT_CPUS = "6,8,10,12,14"
TRIM = 1.0                      # seconds cut from both ends of a run for the CPU window
SAMPLE = 0.1                    # seconds between two readings of the threads' CPU time
ECHO_COUNT = 150000
STREAM_COUNT = 20000000
FILECOPY_MESSAGES = 6144        # messages of 1 MiB: a file of 6 GiB on a tmpfs, written by the sink to /dev/null
FILECOPY_TRIM = 0.15            # the run is short (1.3 s): less is cut from its ends for the CPU window
BLOCKFILE_SIZE = "64M"
BLOCKFILE_SECONDS = 6
REST = 15                       # seconds of rest before a run


def placement():
    """What the cells share, for the record of a take."""
    return {"receiving_side_cpus": SERVER_CPUS, "sending_side_cpus": CLIENT_CPUS, "blockfile_client_cpus": BLOCKFILE_CLIENT_CPUS, "trim_s": TRIM,
            "sample_s": SAMPLE, "rest_s": REST, "file_size": BLOCKFILE_SIZE, "blockfile_seconds": BLOCKFILE_SECONDS, "echo_messages": ECHO_COUNT,
            "stream_messages": STREAM_COUNT, "filecopy_messages": FILECOPY_MESSAGES, "filecopy_trim_s": FILECOPY_TRIM, "allocation_runs": ALLOC_COUNTS}


class Case:
    def __init__(self, key, label, kind, needs=(), **how):
        self.key, self.label, self.kind, self.how, self.needs = key, label, kind, how, needs  # needs: programs, "EXAMPLE/NAME", a build may lack


def cases():
    def load(connections, depth):
        return ["--connections", str(connections), "--depth", str(depth), "--read-percent", "70", "--seconds", str(BLOCKFILE_SECONDS), "--check"]

    return [Case("echo", "echo: one message at a time, waiting for each echo", "echo", count=ECHO_COUNT),
            Case("stream", "stream: 1 KiB messages through the batch calls, 62 to a call", "stream", count=STREAM_COUNT),
            Case("blockfile", "blockfile: 4 connections, 128 outstanding each, 70 % reads, checked", "blockfile", args=load(4, 128)),
            Case("blockfile-two", "blockfile: two servers with a client each at the same time (4 x 128 on each)", "blockfile_two", args=load(4, 128),
                 server_cpus_2="14,16", cpus_2="18,19,20,21,22,23"),
            Case("blockfile-32", "blockfile: 4 connections, 32 outstanding each, 70 % reads, checked", "blockfile", args=load(4, 32)),
            Case("blockfile-simple", "blockfile: the server on receive() and send(), 4 connections, 128 outstanding each, 70 % reads, checked", "blockfile",
                 args=load(4, 128), server="blockfile_server_simple", needs=("blockfile/blockfile_server_simple",)),
            Case("filecopy", "filecopy: a file of 6 GiB from a tmpfs, messages of 1 MiB, the sink writes to /dev/null", "filecopy", messages=FILECOPY_MESSAGES, needs=("filecopy/file_sink",))]


# ------------------------------------------------------------------------------------------------------------------ processes

def task_times(pid):
    """{thread name: ns on a CPU} of the process `pid`, and the process's total."""
    out = {}
    base = "/proc/%d/task" % pid
    try:
        for task in os.listdir(base):
            try:
                with open("%s/%s/comm" % (base, task)) as f:
                    name = f.read().strip()
                with open("%s/%s/schedstat" % (base, task)) as f:
                    out[name] = out.get(name, 0) + int(f.read().split()[0])
            except (FileNotFoundError, ProcessLookupError):
                pass
    except (FileNotFoundError, ProcessLookupError):
        pass
    return out


class Sampler(threading.Thread):
    """The CPU time of every thread of some processes, every SAMPLE seconds: [(time, {process: {thread: ns}})].

    A thread that has ended is not in the next reading, so a thread's time is that of its last reading: a reading is kept while the
    process lives and the window of a run lies well inside it."""

    def __init__(self, pids):
        super().__init__(daemon=True)
        self.pids, self.series, self.stop_flag = pids, [], threading.Event()

    def run(self):
        while not self.stop_flag.is_set():
            now = time.monotonic()
            self.series.append((now, {name: task_times(pid) for name, pid in self.pids.items()}))
            self.stop_flag.wait(SAMPLE)

    def stop(self):
        self.stop_flag.set()
        self.join()


def at(series, when, name):
    """{thread: ns} of process `name` at `when`, from the two readings around it."""
    before = [s for s in series if s[0] <= when]
    after = [s for s in series if s[0] >= when]
    if not before or not after:
        return None
    (t0, a), (t1, b) = before[-1], after[0]
    if t1 == t0:
        return dict(a[name])
    k = (when - t0) / (t1 - t0)
    return {n: a[name].get(n, 0) + k * (b[name].get(n, 0) - a[name].get(n, 0)) for n in set(a[name]) | set(b[name])}


def window_cost(series, start, end, operations):
    """{process: {thread: ns an operation}} over [start, end] of `operations` done in it."""
    out = {}
    for name in series[0][1]:
        x, y = at(series, start, name), at(series, end, name)
        if x is None or y is None:
            return None
        out[name] = {n: (y.get(n, 0) - x.get(n, 0)) / operations for n in sorted(y)}
    return out


def tmpfs(path):
    """The file system type of `path`: the blockfile's file is created only where it is memory."""
    kind = subprocess.run(["stat", "-f", "-c", "%T", path], capture_output=True, text=True).stdout.strip()
    if kind not in ("tmpfs", "ramfs"):
        raise RuntimeError("%s is on a %r file system: the file of the blockfile server is only ever in memory" % (path, kind))


def wait_for_line(path, pattern, tries=200):
    for _ in range(tries):
        try:
            with open(path) as f:
                m = re.search(pattern, f.read(), re.M)
            if m:
                return m
        except FileNotFoundError:
            pass
        time.sleep(0.05)
    raise RuntimeError("no line like %r in %s" % (pattern, path))


def stop(p):
    if p is not None and p.poll() is None:
        p.send_signal(signal.SIGTERM)
        try:
            p.wait(timeout=20)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()


class Runner:
    """Runs a case once. `root` is the build folder of the examples (its `examples/NAME/PROGRAM`)."""

    def __init__(self, root):
        self.root = root

    def program(self, example, name):
        path = os.path.join(self.root, "examples", example, name)
        if not os.access(path, os.X_OK):
            raise RuntimeError("%s is not built" % path)
        return path

    def has(self, case):
        """Whether this build has the programs the case needs (a revision before an example was written has not)."""
        return all(os.access(os.path.join(self.root, "examples", *n.split("/")), os.X_OK) for n in case.needs)

    def run(self, case):
        return getattr(self, "run_" + case.kind)(case)

    def finish(self, series, started, ended, operations, extra, trim=TRIM):
        start, end = started + trim, ended - trim
        if end - start < 2 * SAMPLE:
            raise RuntimeError("the run was too short for a CPU window: %.1f s" % (ended - started))
        # the share of the run that the window holds, for the operations in it
        done = operations * (end - start) / (ended - started)
        cost = window_cost(series, start, end, done)
        return dict(extra, threads=cost, cpu_ns={name: sum(t.values()) for name, t in cost.items()}, window_s=end - start)

    # -------------------------------------------------------------------------------------------------------------- echo

    def run_echo(self, case):
        count = case.how["count"]
        with tempfile.TemporaryDirectory(prefix="mdp_ex_") as d:
            out = os.path.join(d, "server.out")
            server_cmd = ["taskset", "-c", SERVER_CPUS, self.program("echo", "echo_server"), LOCAL, "0", str(count)]
            server = subprocess.Popen(server_cmd, stdout=open(out, "w"), stderr=subprocess.DEVNULL)
            try:
                port = wait_for_line(out, r"^echo server on .*:(\d+)$").group(1)
                client_cmd = ["taskset", "-c", CLIENT_CPUS, self.program("echo", "echo_client"), LOCAL, port, str(count)]
                client = subprocess.Popen(client_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                sampler = Sampler({"server": server.pid, "client": client.pid})
                started = time.monotonic()
                sampler.start()
                said, err = client.communicate(timeout=300)
                ended = time.monotonic()
                sampler.stop()
                server.wait(timeout=30)
            finally:
                stop(server)
        if client.returncode != 0 or ("echoed %d of %d messages" % (count, count)) not in said:
            raise RuntimeError("echo_client exited %d: %s %s" % (client.returncode, said.strip(), err.strip()[-300:]))
        elapsed = ended - started
        return self.finish(sampler.series, started, ended, count,
                           {"rate": count / elapsed, "unit": "round trips/s", "operations": count, "elapsed_s": elapsed, "exit": client.returncode,
                            "says": said.strip(), "command": ["echo_server", LOCAL, "0", str(count)], "client_command": ["echo_client", LOCAL, "PORT", str(count)]})

    # -------------------------------------------------------------------------------------------------------------- stream

    def run_stream(self, case):
        count = case.how["count"]
        with tempfile.TemporaryDirectory(prefix="mdp_ex_") as d:
            out = os.path.join(d, "sink.out")
            sink_cmd = ["taskset", "-c", SERVER_CPUS, self.program("stream", "stream_sink"), LOCAL, "0", str(count)]
            sink = subprocess.Popen(sink_cmd, stdout=open(out, "w"), stderr=subprocess.DEVNULL)
            try:
                port = wait_for_line(out, r"^stream sink on .*:(\d+)$").group(1)
                source_cmd = ["taskset", "-c", CLIENT_CPUS, self.program("stream", "stream_source"), LOCAL, port, str(count)]
                source = subprocess.Popen(source_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                sampler = Sampler({"sink": sink.pid, "source": source.pid})
                started = time.monotonic()
                sampler.start()
                said, err = source.communicate(timeout=300)
                ended = time.monotonic()
                sampler.stop()
                sink.wait(timeout=30)
                with open(out) as f:
                    sink_said = f.read()
            finally:
                stop(sink)
        if source.returncode != 0 or sink.returncode != 0 or ("delivered %d of %d messages" % (count, count)) not in said \
                or ("received %d of %d messages, 0 wrong" % (count, count)) not in sink_said:
            raise RuntimeError("stream exited %d and %d: %s %s" % (source.returncode, sink.returncode, said.strip(), err.strip()[-300:]))
        elapsed = ended - started
        return self.finish(sampler.series, started, ended, count,
                           {"rate": count / elapsed, "unit": "messages/s", "operations": count, "elapsed_s": elapsed, "exit": source.returncode,
                            "says": said.strip() + "; " + sink_said.strip().splitlines()[-1], "command": ["stream_sink", LOCAL, "0", str(count)],
                            "client_command": ["stream_source", LOCAL, "PORT", str(count)]})

    # -------------------------------------------------------------------------------------------------------------- blockfile

    # -------------------------------------------------------------------------------------------------------------- filecopy

    def run_filecopy(self, case):
        messages = case.how["messages"]
        with tempfile.TemporaryDirectory(prefix="mdp_ex_", dir="/tmp") as d:
            tmpfs(d)
            data, out = os.path.join(d, "in"), os.path.join(d, "sink.out")
            make_file(data, messages)
            sink_cmd = ["taskset", "-c", SERVER_CPUS, self.program("filecopy", "file_sink"), LOCAL, "0", "/dev/null", str(messages << 20)]
            sink = subprocess.Popen(sink_cmd, stdout=open(out, "w"), stderr=subprocess.DEVNULL)
            try:
                port = wait_for_line(out, r"^file sink on .*:(\d+)$").group(1)
                source_cmd = ["taskset", "-c", CLIENT_CPUS, self.program("filecopy", "file_source"), LOCAL, port, data]
                source = subprocess.Popen(source_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                sampler = Sampler({"sink": sink.pid, "source": source.pid})
                started = time.monotonic()
                sampler.start()
                said, err = source.communicate(timeout=600)
                ended = time.monotonic()
                sampler.stop()
                sink.wait(timeout=30)
                with open(out) as f:
                    sink_said = f.read()
            finally:
                stop(sink)
        if source.returncode != 0 or sink.returncode != 0 or ("delivered %d of %d messages" % (messages, messages)) not in said \
                or ("received %d of %d messages, 0 wrong" % (messages, messages)) not in sink_said:
            raise RuntimeError("filecopy exited %d and %d: %s %s" % (source.returncode, sink.returncode, said.strip(), err.strip()[-300:]))
        elapsed = ended - started
        return self.finish(sampler.series, started, ended, messages,
                           {"rate": messages / elapsed, "unit": "messages of 1 MiB/s", "operations": messages, "elapsed_s": elapsed, "exit": source.returncode,
                            "says": said.strip() + "; " + sink_said.strip().splitlines()[-1], "command": ["file_sink", LOCAL, "0", "/dev/null", str(messages << 20)],
                            "client_command": ["file_source", LOCAL, "PORT", "FILE"]}, trim=FILECOPY_TRIM)

    def run_blockfile_two(self, case):
        """Two servers with a client each at the same time, each pair on CPUs of its own and a file of its own: what a second server context
        would add if the programs were one server over several contexts (they are not: the file is the one of a server)."""
        second = Case(case.key, case.label, "blockfile", args=case.how["args"], server_cpus=case.how["server_cpus_2"], cpus=case.how["cpus_2"])
        answer = {}
        thread = threading.Thread(target=lambda: answer.update(run=self.run_blockfile(second)))
        thread.start()
        try:
            first = self.run_blockfile(case)
        finally:
            thread.join()
        if "run" not in answer:
            raise RuntimeError("the second pair failed")
        other = answer["run"]
        return dict(first, rate=first["rate"] + other["rate"], pairs=[first["rate"], other["rate"]], second=other, unit="operations/s, two pairs")

    def run_blockfile(self, case):
        args = case.how["args"]
        with tempfile.TemporaryDirectory(prefix="mdp_ex_", dir="/tmp") as d:
            tmpfs(d)
            data, out = os.path.join(d, "blocks"), os.path.join(d, "server.out")
            server_cmd = ["taskset", "-c", case.how.get("server_cpus", SERVER_CPUS), self.program("blockfile", case.how.get("server", "blockfile_server")), LOCAL, "0", data, "--size", BLOCKFILE_SIZE]
            server = subprocess.Popen(server_cmd, stdout=open(out, "w"), stderr=subprocess.DEVNULL)
            try:
                port = wait_for_line(out, r"^blockfile server on .*:(\d+): \d+ blocks$").group(1)
                client_cmd = ["taskset", "-c", case.how.get("cpus", BLOCKFILE_CLIENT_CPUS), self.program("blockfile", "blockfile_client"), LOCAL, port] + args
                client = subprocess.Popen(client_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                sampler = Sampler({"server": server.pid, "client": client.pid})
                started = time.monotonic()
                sampler.start()
                said, err = client.communicate(timeout=600)
                ended = time.monotonic()
                sampler.stop()
            finally:
                stop(server)
            with open(out) as f:
                server_said = f.read()
        parsed = parse_blockfile(said)
        if client.returncode != 0 or parsed is None or parsed["wrong"] != 0 or parsed["timeouts"] != 0 or parsed["error_replies"] != 0:
            raise RuntimeError("blockfile_client exited %d: %s %s" % (client.returncode, said.strip()[-600:], err.strip()[-300:]))
        served = re.search(r"^served (\d+) reads, (\d+) writes in (\d+) confirmations; refused (\d+); malformed (\d+); not sent (\d+)$", server_said, re.M)
        parsed.update(server_not_sent=int(served.group(6)), server_malformed=int(served.group(5)), server_refused=int(served.group(4))) if served else None
        # the load starts when the connections have asked the size of the file, a few milliseconds after the program: its seconds are
        # the client's own window
        window = parsed["seconds"]
        operations = parsed["ops_per_s"] * window
        run = self.finish(sampler.series, started, started + window, operations,
                          {"rate": parsed["ops_per_s"], "unit": "operations/s", "operations": operations, "elapsed_s": window, "exit": client.returncode,
                           "says": parsed["says"], "client": parsed, "command": [case.how.get("server", "blockfile_server"), LOCAL, "0", "FILE", "--size", BLOCKFILE_SIZE],
                           "client_command": ["blockfile_client", LOCAL, "PORT"] + args})
        return run


def make_file(path, messages):
    """A file of `messages` MiB of one random MiB repeated (a tmpfs: the data is only ever in memory)."""
    block = os.urandom(1 << 20)
    with open(path, "wb") as f:
        for _ in range(messages):
            f.write(block)


def parse_blockfile(text):
    """The numbers of the client's report; None when it has not the lines."""
    head = re.search(r"^(\d+) connections x (\d+) outstanding, (\d+) % reads, ([\d.]+) s, (\d+) blocks$", text, re.M)
    lines = {m.group(1): m for m in re.finditer(r"^(read|write)\s+(\d+) ops\s+(\d+) IOPS\s+([\d.]+) MiB/s\s+p50 (\d+) us\s+p99 (\d+) us$", text, re.M)}
    failed = re.search(r"^failed: (\d+) timeouts, (\d+) error replies$", text, re.M)
    confirmations = re.search(r"^write confirmations: (\d+) writes in (\d+) messages", text, re.M)
    checked = re.search(r"^checked: (\d+) blocks read, (\d+) never written, (\d+) wrong$", text, re.M)
    if not (head and failed and "read" in lines and "write" in lines):
        return None
    out = {"connections": int(head.group(1)), "depth": int(head.group(2)), "seconds": float(head.group(4)), "blocks": int(head.group(5)),
           "timeouts": int(failed.group(1)), "error_replies": int(failed.group(2)), "wrong": int(checked.group(3)) if checked else 0,
           "checked_blocks": int(checked.group(1)) if checked else 0, "never_written": int(checked.group(2)) if checked else 0,
           "says": " | ".join(l for l in text.strip().splitlines()[1:])}
    for kind in ("read", "write"):
        m = lines[kind]
        out[kind] = {"ops": int(m.group(2)), "iops": int(m.group(3)), "mib_s": float(m.group(4)), "p50_us": int(m.group(5)), "p99_us": int(m.group(6))}
    out["ops_per_s"] = out["read"]["ops"] / out["seconds"] + out["write"]["ops"] / out["seconds"]
    out["mib_s"] = out["read"]["mib_s"] + out["write"]["mib_s"]
    if confirmations:
        out["confirmations"] = int(confirmations.group(2))
    return out


# ------------------------------------------------------------------------------------------------------------------ allocations

ALLOC_LIB = "libmdp_count_allocs.so"
ALLOC_COUNTS = {"echo": (20000, 100000), "stream": (4000000, 20000000), "blockfile": (50000, 200000), "filecopy": (256, 1024)}  # operations of the two runs


def find_alloc_lib():
    """The counting `operator new` of a `-Dcount_allocs=true` build of this tree (preloaded; see tools/collect/allocs.py), or None."""
    for base in (os.path.join(ROOT, "build"), os.path.join(ROOT, "..", "build")):
        for root, _, files in os.walk(base):
            if ALLOC_LIB in files:
                return os.path.join(root, ALLOC_LIB)
    return None


def counted_run(runner, case, operations, lib):
    """One run of a case with `operations` operations (a blockfile: this many on each of its 4 connections) and both programs counting their
    `operator new` calls: {"server": calls, "client": calls, "operations": all operations}."""
    with tempfile.TemporaryDirectory(prefix="mdp_ex_", dir="/tmp") as d:
        def env(name):
            return dict(os.environ, LD_PRELOAD=lib, MDP_COUNT_ALLOCS_FILE=os.path.join(d, name + ".count"))
        example = {"echo": ("echo_server", "echo_client", "echo server"), "stream": ("stream_sink", "stream_source", "stream sink"),
                   "blockfile": (case.how.get("server", "blockfile_server"), "blockfile_client", "blockfile server"),
                   "filecopy": ("file_sink", "file_source", "file sink")}[case.kind]
        out = os.path.join(d, "server.out")
        if case.kind == "blockfile":
            server_args = [LOCAL, "0", os.path.join(d, "blocks"), "--size", BLOCKFILE_SIZE]
            tmpfs(d)
        elif case.kind == "filecopy":
            tmpfs(d)
            make_file(os.path.join(d, "in"), operations)
            server_args = [LOCAL, "0", "/dev/null", str(operations << 20)]
        else:
            server_args = [LOCAL, "0", str(operations)]
        server = subprocess.Popen(["taskset", "-c", SERVER_CPUS, runner.program(case.kind, example[0])] + server_args, stdout=open(out, "w"),
                                  stderr=subprocess.DEVNULL, env=env("server"))
        try:
            port = wait_for_line(out, r"^%s on .*:(\d+)(: \d+ blocks)?$" % example[2]).group(1)
            if case.kind == "blockfile":
                client_args = [LOCAL, port, "--connections", "4", "--depth", "128", "--read-percent", "70", "--ops", str(operations), "--check"]
                total = 4 * operations
            elif case.kind == "filecopy":
                client_args, total = [LOCAL, port, os.path.join(d, "in")], operations
            else:
                client_args, total = [LOCAL, port, str(operations)], operations
            client = subprocess.run(["taskset", "-c", CLIENT_CPUS if case.kind != "blockfile" else BLOCKFILE_CLIENT_CPUS, runner.program(case.kind, example[1])] + client_args,
                                    capture_output=True, text=True, env=env("client"), timeout=600)
            if client.returncode != 0:
                raise RuntimeError("%s exited %d: %s" % (example[1], client.returncode, client.stdout[-300:]))
            server.wait(timeout=30) if case.kind not in ("blockfile",) else None
        finally:
            stop(server)
        counts = {}
        for name in ("server", "client"):
            with open(os.path.join(d, name + ".count")) as f:
                counts[name] = int(f.read().split()[1])
    return dict(counts, operations=total)


def allocations(runner, case, lib):
    """Operator new calls an operation costs once the programs are running: the difference of two runs of different length, so that
    what is allocated once (the contexts, the slots) cancels; and the calls of the shorter run, which hold all that is allocated once."""
    small_n, large_n = ALLOC_COUNTS[case.kind]
    small, large = counted_run(runner, case, small_n, lib), counted_run(runner, case, large_n, lib)
    extra = large["operations"] - small["operations"]
    return {"short_run": small, "long_run": large, "per_operation": {side: (large[side] - small[side]) / extra for side in ("server", "client")}}


# ------------------------------------------------------------------------------------------------------------------ the take

def build(side, rev, ladder):
    """The build folder of the examples of the library at `rev` (a clone of its own, release); None-free: stops when it cannot.

    `rev` may be `LIBRARY+examples@REVISION`: the library at LIBRARY with the examples folder of REVISION in place of its own, to read
    what a change of the examples did on one library (the examples that need a call the library has not, `filecopy`, are left out)."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import builds
    top = os.path.join(builds.DEFAULT_ROOT, "examples-" + side)
    repo = ladder.mdp_source()
    rev, _, other = rev.partition("+examples@")
    commit = builds.git(repo, "rev-parse", "--verify", rev + "^{commit}")
    source = os.path.join(top, "mdp")
    if other and os.path.isdir(os.path.join(source, ".git")):  # the folder of an earlier take holds the examples of another revision: back to the library's
        builds.git(source, "checkout", "-q", "--", ".")
    builds.clone(repo, commit, source)
    if other:
        newer = builds.git(repo, "rev-parse", "--verify", other + "^{commit}")
        shutil.rmtree(os.path.join(source, "examples"))
        os.makedirs(os.path.join(source, "examples"))
        archive = subprocess.run(["git", "-C", repo, "archive", newer, "examples"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", source], input=archive, check=True)
        if "claim_message" not in open(os.path.join(source, "include", "mdp", "batch.h")).read():
            path = os.path.join(source, "examples", "meson.build")
            with open(path) as f:
                text = f.read()
            with open(path, "w") as f:
                f.write(text.replace("    subdir('filecopy')\n", ""))
        commit += "+examples@" + newer
    folder = os.path.join(top, "build")
    builds.configure(folder, source, "-Dtests=false", "-Dexamples=true")
    builds.run(["ninja", "-C", folder])
    if not other:
        builds.unchanged(source)
    return folder, commit


def take_allocations(builds, ladder, only=None, log=sys.stderr):
    """{(case key, side): allocations(...)} for every case and side (one pair of runs each); {} where there is no counting library."""
    lib = find_alloc_lib()
    if lib is None:
        print("ladder: no %s (meson setup build/alloc -Dcount_allocs=true): the allocations are not taken" % ALLOC_LIB, file=log)
        return {}
    out = {}
    seen = set()
    for case in cases():
        program = (case.kind, case.how.get("server"))
        if (only is not None and case.key not in only) or program in seen or case.kind not in ALLOC_COUNTS:
            continue
        seen.add(program)  # one case of each program: the load does not change what an operation allocates
        for side, root in builds:
            if not Runner(root).has(case):
                continue
            out[(case.key, side)] = allocations(Runner(root), case, lib)
            print("ladder: %s %s allocations a operation: %s" % (side, case.key, out[(case.key, side)]["per_operation"]), file=log)
    return out


def take(builds, rounds, ladder, only=None, checkpoint=None, log=sys.stderr):
    """The cases of `cases()` on every build of `builds` ([(side, build folder)]), `rounds` times each, the rounds and the sides
    interleaved (so that a drift of the host falls on every side), a rest before each run (a laptop that has run flat out gives less):
    [{key, side, label, kind, runs, failed}]."""
    chosen = [c for c in cases() if only is None or c.key in only]
    runners = {side: Runner(root) for side, root in builds}
    rows = {(c.key, side): {"key": c.key, "side": side, "label": c.label, "kind": c.kind, "runs": [], "failed": []} for c in chosen for side, _ in builds}
    for n in range(1, rounds + 1):
        for case in chosen:
            for side, _ in builds:
                if not runners[side].has(case):
                    continue
                row = rows[(case.key, side)]
                time.sleep(REST)
                quiet = ladder.wait_for_quiet()
                try:
                    got = ladder.measured("%s %s round %d" % (side, case.key, n), lambda case=case, side=side: runners[side].run(case), log=log)
                except (RuntimeError, subprocess.TimeoutExpired, OSError, KeyError, ValueError) as e:
                    row["failed"].append({"round": n, "why": str(e)[-500:]})
                    print("ladder: %s %s round %d FAILED: %s" % (side, case.key, n, e), file=log)
                    continue
                run = dict(got["result"], round=n, busy_before=quiet, load=got["before"].get("load"), reasons=got["reasons"], discarded=got["discarded"])
                row["runs"].append(run)
                print("ladder: %s %s round %d: %.0f %s" % (side, case.key, n, run["rate"], run["unit"]), file=log)
                log.flush()
        if checkpoint:
            checkpoint(list(rows.values()))
    return [r for r in rows.values() if r["runs"] or r["failed"]]
