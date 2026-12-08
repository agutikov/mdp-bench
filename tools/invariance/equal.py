#!/usr/bin/env python3
"""equal.py TEST_BUILD [--reference BUILD]: does a build behave as the reference build does? One command; the exit status
is the answer. No timing is judged.

  TEST_BUILD, --reference   build folders that hold src/peer/mdp_peer, tests/helper_peer and tests/invariance_driver
                            (tools/builds.py makes them); without --reference the unoptimized build of
                            tools/invariance/reference.toml is made once under build/sides/
  --test-env NAME=VALUE     set for the processes of the test build only (MDP_MUTATION=... on a mutation build: a build that
                            is deliberately wrong must be told apart)
  --test-config KEYS        library keys (key=value, separated by ;) of every context of the test build only: the same answer at
                            another setting of a key. The peers' summaries must show them; sizes are written in bytes.
  --part wire,peer,api      the parts to run (default all)
  --no-cross                the peer part without the pairings of one end of each build (a change of the wire)
  --only NAME,...           scenarios by name
  --quick                   smaller counts: for the tests of this command
  --no-build                do not run ninja on the two folders first

  wire   the 1:1 scenario of tools/invariance/run.py (tests/helper_peer and the datagram tap), alone, beside an idle second
         instance, and without retransmission. Compared: the set of (id, flags, size, payload hash) of the data received.
  peer   groups of mdp_peer: one-way, request/response, both ways, 4:1, 1:4, 2:2, large blocks, and seeded loss,
         duplication, reordering and corruption by the packet filter; each scenario with both ends of one build and, unless
         --no-cross, one end of each. Compared with reference>reference, per peer: exit status, the status of every
         verdict, the counts of messages and bytes sent, confirmed and verified, the digest of the delivered set in total
         and per source. Every run is clean: exit 0, no failed verdict, eligible by tools/verify_run.py.
  api    tests/invariance_driver of each build (two contexts through seeded filters, held to tests/oracle/oracle.h of its
         mdp; restarts of the receiver and stops under load included). Compared: its `same` lines; every condition holds.

Counts that depend on timing (datagrams, retransmissions) are shown and not compared, and a memory verdict that a run was
too short to give is not told from a pass. Exit status: 0 every condition held
on both builds and everything compared is equal; 1 a difference or a condition that did not hold; 2 it could not run.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import run as wire_harness  # noqa: E402  (tools/invariance/run.py)

REFERENCE = os.path.join(HERE, "reference.toml")
PARTS = ("wire", "peer", "api")
CONFIG_ENV = "MDP_INVARIANCE_CONFIG"   # --test-config: read by tools/invariance/driver.cc, and by equal.py for the peers
SIDES = ("reference", "test")
NEEDED = {"wire": "tests/helper_peer", "peer": "src/peer/mdp_peer", "api": "tests/invariance_driver"}
LOCAL = "127.0.0.1"
COMMON = ["--log-level", "warn", "--stats-interval", "20ms", "--linger", "300ms", "--drain-timeout", "30s"]
SANITIZER_SLACK = ["--rss-slack", "512MiB"]  # of the memory verdict: the shadow memory and the quarantine count as resident
FAST = "packet_retransmission_timeout=20ms,peer_heartbeat_delay=10ms,retransmission_retry_limit=60"
FIELDS = ("role", "tx_messages", "tx_payload_bytes", "tx_confirmed", "tx_timed_out", "tx_refused", "requests_sent",
          "responses_received", "responses_sent", "requests_timed_out", "rx_verified", "rx_verified_bytes", "rx_mismatches",
          "rx_duplicates", "rx_missing", "rx_sources", "rx_sources_ended", "delivered_digest", "verification_clean",
          "primary_label", "drain_completed")
# The memory verdict of a run too short for a growth fit (too few samples, too little progress, none in the last third):
# whether a run is long enough for it depends on time, so it is not told apart from a pass.
MEMORY = "verdicts.bounded_memory"
TOO_SHORT = "unavailable: run too short"


class CannotRun(Exception):
    pass


class Out:
    """The lines of the answer: `part  scenario  equal | DIFFERS  text`."""

    def __init__(self):
        self.differences = 0

    def equal(self, part, scenario, text=""):
        print("%-6s %-18s equal    %s" % (part, scenario, text), flush=True)

    def differs(self, part, scenario, lines):
        for line in lines:
            self.differences += 1
            print("%-6s %-18s DIFFERS  %s" % (part, scenario, line), flush=True)


# ------------------------------------------------------------------------------------------------------------------- wire
def with_environment(extra, call):
    saved = dict(os.environ)
    os.environ.update(extra)
    try:
        return call()
    finally:
        os.environ.clear()
        os.environ.update(saved)


def wire(builds, envs, out, only, quick):
    count = 500 if quick else 2000
    with tempfile.TemporaryDirectory(prefix="equal-wire-") as wd:
        tap = wire_harness.build_tap(wd)
        for mode, name in (("helper", "alone"), ("helper2", "idle-instance"), ("noretx", "no-retransmission")):
            if only and name not in only:
                continue
            got, problems = {}, []
            for side in SIDES:
                helper = os.path.join(builds[side], "tests", "helper_peer")
                r = with_environment(envs[side], lambda: wire_harness.run_once(helper, tap, count, wd, mode))
                rows = wire_harness.read_tap(os.path.join(wd, "y.tap"))
                data = sorted({(x[2], x[1], x[3], x[5]) for x in rows if x[0] == "R" and not x[1] & 0x80})
                got[side] = (len(data), hashlib.sha256(repr(data).encode()).hexdigest()[:16])
                problems += ["%s: %s" % (side, p) for p in r["problems"]]
            if got["reference"] != got["test"]:
                problems.append("data received: reference %d (%s), test %d (%s)" % (*got["reference"], *got["test"]))
            if problems:
                out.differs("wire", name, problems)
            else:
                out.equal("wire", name, "%d data messages received, set %s" % got["test"])


# ------------------------------------------------------------------------------------------------------------------- peer
def sanitized(build):
    """True when the build folder was configured with a sanitizer."""
    try:
        with open(os.path.join(build, "meson-info", "intro-buildoptions.json")) as f:
            return any(o["name"] == "b_sanitize" and o["value"] not in ("none", []) for o in json.load(f))
    except (OSError, ValueError, KeyError):
        return False


def keys_of(text):
    """{key: value} of a configuration string, pairs separated by , or ; (as mdp_peer --config takes them)."""
    return dict(x.strip().split("=", 1) for x in re.split("[,;]", text) if x.strip())


def with_config(args, keys):
    """The arguments of a peer with the keys on top of its --config."""
    if not keys:
        return args
    if "--config" not in args:
        return args + ["--config", ";".join("%s=%s" % kv for kv in keys.items())]
    at = args.index("--config") + 1
    merged = dict(keys_of(args[at]), **keys)
    return args[:at] + [";".join("%s=%s" % kv for kv in merged.items())] + args[at + 1:]


class Peer:
    def __init__(self, work, binary, name, args, listen, env):
        self.name = name
        base = os.path.join(work, name)
        self.json, self.verdicts = base + ".json", base + ".verdicts.json"
        self.log = open(base + ".log", "w+")
        argv = [binary, "--listen", listen, "--json", self.json, "--verdicts", self.verdicts] + COMMON + args
        try:
            self.p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=self.log, text=True, env=env)
        except OSError as e:
            raise CannotRun("%s: %s" % (binary, e))
        line = self.p.stdout.readline()
        while line and "listening on" not in line:
            line = self.p.stdout.readline()
        m = re.search(r"listening on (\S+):(\d+)", line)
        if not m:
            self.p.kill()
            self.log.seek(0)
            raise CannotRun("%s did not start: %s" % (name, self.log.read()[-500:]))
        self.port = int(m.group(2))

    def wait(self):
        try:
            self.p.communicate(timeout=180)
        except subprocess.TimeoutExpired:
            self.p.kill()
            self.p.communicate()
        self.rc = self.p.returncode
        try:
            with open(self.json) as f:
                self.summary = json.load(f)
            with open(self.verdicts) as f:
                self.doc = json.load(f)
        except (OSError, ValueError):
            self.summary = self.doc = None
        return self

    def close(self):
        if self.p.poll() is None:
            self.p.kill()
            self.p.wait()
        self.log.close()


def receiver(sources, extra=()):
    return ["--expect-sources", str(sources), "--duration", "120s"] + list(extra)


def one_to_one(load, both=()):
    def scenario(start):
        r = start("recv", "r", receiver(1, both), "%s:0" % LOCAL)
        s = start("send", "s", ["--dest", "%s:%d" % (LOCAL, r.port), "--id", "7"] + list(both) + load, "%s:0" % LOCAL)
        return [s, r]
    return scenario


def reqresp(load, both=()):
    def scenario(start):
        r = start("recv", "r", receiver(1, list(both) + ["--pattern", "reqresp", "--id", "9"]), "%s:0" % LOCAL)
        s = start("send", "s", ["--pattern", "reqresp", "--dest", "%s:%d" % (LOCAL, r.port), "--id", "7"] + list(both) + load, "%s:0" % LOCAL)
        return [s, r]
    return scenario


def both_ways(load):
    def scenario(start):
        pa, pb = wire_harness.free_port(), wire_harness.free_port()
        a = start("send", "a", ["--pattern", "bi", "--dest", "%s:%d" % (LOCAL, pb), "--expect-sources", "1", "--id", "7"] + load, "%s:%d" % (LOCAL, pa))
        b = start("recv", "b", ["--pattern", "bi", "--dest", "%s:%d" % (LOCAL, pa), "--expect-sources", "1", "--id", "9"] + load, "%s:%d" % (LOCAL, pb))
        return [a, b]
    return scenario


def many_to_one(n, load):
    def scenario(start):
        r = start("recv", "r", receiver(n), "%s:0" % LOCAL)
        ss = [start("send", "s%d" % i, ["--dest", "%s:%d" % (LOCAL, r.port), "--id", str(11 + i), "--seed", str(i + 1)] + load, "%s:0" % LOCAL) for i in range(n)]
        return ss + [r]
    return scenario


def one_to_many(weights, load):
    def scenario(start):
        rs = [start("recv", "r%d" % i, receiver(1), "%s:0" % LOCAL) for i in range(len(weights))]
        dests = []
        for r, w in zip(rs, weights):
            dests += ["--dest", "%s:%d@%d" % (LOCAL, r.port, w)]
        return [start("send", "s", dests + ["--id", "7"] + load, "%s:0" % LOCAL)] + rs
    return scenario


def two_to_two(load):
    def scenario(start):
        rs = [start("recv", "r%d" % i, receiver(2), "%s:0" % LOCAL) for i in range(2)]
        ss = [start("send", "s%d" % i, ["--dest", "%s:%d" % (LOCAL, rs[0].port), "--dest", "%s:%d" % (LOCAL, rs[1].port), "--id", str(21 + i)] + load, "%s:0" % LOCAL)
              for i in range(2)]
        return ss + rs
    return scenario


def peer_scenarios(quick):
    """[(name, scenario)]: the counts of --quick are a tenth."""
    def n(count):
        return str(max(100, count // 10) if quick else count)

    def faults(extra, config=FAST):
        return one_to_one(["--count", "300" if quick else "1000", "--size", "64-3000"], ["--config", config, "--linger", "800ms"] + extra)
    return (
        ("uni-sizes", one_to_one(["--count", n(20000), "--size", "64,1KiB,1400,4KiB", "--seed", "5"])),
        ("uni-64", one_to_one(["--count", n(50000), "--size", "64", "--seed", "1"])),
        ("uni-large", one_to_one(["--count", n(200), "--size", "64KiB-1MiB", "--seed", "2"])),
        ("uni-8k-blocks", one_to_one(["--count", n(300), "--size", "1KiB-1MiB", "--seed", "4"], ["--block-size", "8KiB"])),
        ("reqresp-4k-blocks", reqresp(["--count", n(20000), "--size", "4KiB", "--outstanding", "64"], ["--block-size", "4KiB"])),
        ("reqresp-1k-blocks", reqresp(["--count", n(20000), "--size", "4KiB", "--outstanding", "64"])),
        ("reqresp-1-open", reqresp(["--count", n(5000), "--size", "100-3000", "--outstanding", "1", "--seed", "7"])),
        ("both-ways", both_ways(["--count", n(5000), "--size", "64-3000", "--seed", "3"])),
        ("4-to-1", many_to_one(4, ["--count", n(3000), "--size", "64-3000"])),
        ("1-to-4", one_to_many([1, 1, 2, 4], ["--count", n(8000), "--size", "64-3000", "--seed", "6"])),
        ("2-to-2", two_to_two(["--count", n(4000), "--size", "64-3000", "--seed", "8"])),
        ("faults-drop", faults(["--drop-rate", "0.1", "--seed", "3"])),
        ("faults-dup", faults(["--dup-rate", "0.2", "--seed", "3"])),
        ("faults-reorder", faults(["--reorder-rate", "0.2", "--seed", "3"])),
        ("faults-mixed", faults(["--drop-rate", "0.05", "--dup-rate", "0.1", "--reorder-rate", "0.1", "--seed", "3"])),
        ("faults-corrupt", faults(["--corrupt-rate", "0.1", "--corrupt-min-size", "1044", "--seed", "3"], "checksum=crc32c," + FAST)),
    )


def observed(peers):
    """{peer name: what is compared} of one run."""
    out = {}
    for p in peers:
        if p.summary is None:
            out[p.name] = {"exit": p.rc}
            continue
        o = {k: p.summary[k] for k in FIELDS}
        o["exit"] = p.rc
        o.update(("verdicts.%s" % n, v["status"]) for n, v in p.doc["verdicts"].items())
        memory = p.doc["verdicts"].get("bounded_memory", {})
        if memory.get("status") == "unavailable" and memory.get("detail", "").endswith("no growth is claimed"):
            o[MEMORY] = TOO_SHORT
        o["eligible"] = p.doc["eligible"]
        o["sources"] = sorted((s["src"], s["stream"], s["received"], s["announced"], s["ended"], s["digest"]) for s in p.summary["sources"])
        out[p.name] = o
    return out


def peer_differences(base, got):
    """[(peer name, key, value, value of the reference)] of what is compared of two runs and differs."""
    out = []
    for who in sorted(base):
        for k in sorted(set(base[who]) | set(got.get(who, {}))):
            a, b = got.get(who, {}).get(k), base[who].get(k)
            if a != b and not (k == MEMORY and {a, b} == {TOO_SHORT, "pass"}):
                out.append((who, k, a, b))
    return out


def eligibility(verify_run, builds, peers):
    """Problems of the run's eligibility. The tool re-evaluates the verdicts' evidence with a build of mdp_peer and reads the
    documents by the layout it knows: a run of one build is judged by that build; the documents of a build that wrote an older
    layout cannot be read by it, and its own word (stored eligibility, no verdict failed) stands."""
    sides = {p.side for p in peers}
    current = verify_run.load_schema()["x-schema-version"]
    if len(sides) == 1 and all(p.doc.get("verdict_schema") == current for p in peers):
        judge = os.path.join(builds[sides.pop()], "src", "peer", "mdp_peer")
        report, ok = verify_run.check_run([p.verdicts for p in peers], judge, [p.json for p in peers])
        return [] if ok and report["eligible"] else ["the run is not eligible: %s" % "; ".join(report["errors"])[:300]]
    return ["%s: the run is not eligible by its own verdicts" % p.name for p in peers if not p.doc["eligible"]]


def run_pairing(builds, envs, scenario, senders, receivers):
    """(observed, problems) of one run of a scenario with the senders of one build and the receivers of another."""
    import verify_run  # needs the mdp source tree (tools/mdp_tree.py)
    with tempfile.TemporaryDirectory(prefix="equal-peer-") as work:
        started = []

        def start(end, name, args, listen):
            side = senders if end == "send" else receivers
            slack = SANITIZER_SLACK if sanitized(builds[side]) else []
            keys = keys_of(envs[side].get(CONFIG_ENV, ""))
            p = Peer(work, os.path.join(builds[side], "src", "peer", "mdp_peer"), name, with_config(args, keys) + slack, listen, dict(os.environ, **envs[side]))
            p.side = side
            started.append(p)
            return p
        try:
            peers = scenario(start)
            for p in peers:
                p.wait()
        finally:
            for p in started:
                p.close()
        got = observed(peers)
        problems = ["%s: exit status %s" % (p.name, p.rc) for p in peers if p.rc != 0]
        for p in peers:
            applied = keys_of(p.summary["library_config"]) if p.summary is not None else {}
            problems += ["%s: the key %s=%s did not reach the library" % (p.name, k, v)
                         for k, v in keys_of(envs[p.side].get(CONFIG_ENV, "")).items() if p.summary is not None and applied.get(k) != v]
        problems += ["%s: no summary" % p.name for p in peers if p.summary is None]
        if all(p.summary is not None for p in peers):
            problems += ["%s: verdict %s fails" % (p.name, n) for p in peers for n, v in sorted(p.doc["verdicts"].items()) if v["status"] == "fail"]
            problems += eligibility(verify_run, builds, peers)
    return got, problems


def peer(builds, envs, out, only, quick, cross):
    pairings = [("test", "test")] + ([("reference", "test"), ("test", "reference")] if cross else [])
    for name, scenario in peer_scenarios(quick):
        if only and name not in only:
            continue
        base, problems = run_pairing(builds, envs, scenario, "reference", "reference")
        problems = ["reference>reference %s" % p for p in problems]
        for senders, receivers in pairings:
            label = "%s>%s" % (senders, receivers)
            got, found = run_pairing(builds, envs, scenario, senders, receivers)
            problems += ["%s %s" % (label, p) for p in found]
            problems += ["%s %s.%s: %r, reference %r" % ((label,) + d) for d in peer_differences(base, got)]
        if problems:
            out.differs("peer", name, problems)
        else:
            out.equal("peer", name, "%d pairings; verified %d, delivered %s" % (
                1 + len(pairings), sum(o["rx_verified"] for o in base.values()), " ".join(o["delivered_digest"] for _n, o in sorted(base.items()) if o["rx_verified"])))


# -------------------------------------------------------------------------------------------------------------------- api
# What the driver of an older build called its lines: the reference may be such a build, and the same quantity is compared
# under one name.
DRIVER_NAMES = {"delivered": "received", "second_delivered_new": "second_run_received_new",
                "second_delivered_pending": "second_run_received_pending", "delivered_equals_confirmed": "received_equals_confirmed"}


def parse_driver(text):
    """{scenario: {"same": {key: value}, "info": {...}, "problems": [...], "end": ok|failed|None}} of the driver's output."""
    out, current = {}, None
    for line in text.splitlines():
        word, _, rest = line.partition(" ")
        if word == "begin":
            current = out.setdefault(rest, {"same": {}, "info": {}, "problems": [], "end": None})
        elif current is None:
            continue
        elif word in ("same", "info"):
            key, _, value = rest.partition(" ")
            current[word][DRIVER_NAMES.get(key, key)] = value
        elif word == "problem":
            current["problems"].append(rest)
        elif word == "end":
            current["end"] = rest.rpartition(" ")[2]
            current = None
    return out


def compare_api(reference, test):
    """[difference] of one scenario's two results (None: the scenario did not report)."""
    lines = []
    for side, r in (("reference", reference), ("test", test)):
        if r is None:
            lines.append("%s: the scenario did not report" % side)
            continue
        lines += ["%s: %s" % (side, p) for p in r["problems"]]
        if r["end"] is None:
            lines.append("%s: the scenario did not end" % side)
    if reference is not None and test is not None:
        for key in sorted(set(reference["same"]) | set(test["same"])):
            a, b = reference["same"].get(key), test["same"].get(key)
            if a != b:
                lines.append("%s: reference %s, test %s" % (key, a, b))
    return lines


def api(builds, envs, out, only, quick):
    results, ends = {}, {}
    names = None
    for side in SIDES:
        driver = os.path.join(builds[side], "tests", "invariance_driver")
        listed = subprocess.run([driver, "--list"], capture_output=True, text=True)
        if listed.returncode != 0:
            raise CannotRun("%s --list failed: %s" % (driver, listed.stderr[-300:]))
        if names is None:
            names = [n for n in listed.stdout.split() if not only or n in only]
        if not names:
            return
        args = [driver] + (["--messages", "1000"] if quick else []) + [n for n in names if n in listed.stdout.split()]
        try:
            r = subprocess.run(args, capture_output=True, text=True, env=dict(os.environ, **envs[side]), timeout=900)
            results[side] = parse_driver(r.stdout)
            ends[side] = (r.returncode, r.stderr[-300:])
        except subprocess.TimeoutExpired as e:
            results[side] = parse_driver((e.stdout or b"").decode(errors="replace"))
            ends[side] = (None, "stopped after %d s" % e.timeout)
    for side, (code, tail) in ends.items():
        # a program that ended badly although every scenario it reported holds (a sanitizer's report, a crash on exit)
        if code != 0 and not any(r["problems"] or r["end"] != "ok" for r in results[side].values()):
            out.differs("api", "driver", ["%s: exit status %s: %s" % (side, code, " ".join(tail.split()))])
    for name in names:
        a, b = results["reference"].get(name), results["test"].get(name)
        lines = compare_api(a, b)
        if lines:
            out.differs("api", name, lines)
        else:
            out.equal("api", name, " ".join("%s=%s" % kv for kv in sorted(b["same"].items()) if kv[0] in ("received", "second_run_received_new", "confirmed", "restarted", "received_equals_confirmed")))


# ------------------------------------------------------------------------------------------------------------------- main
def reference_build():
    """The folder of the unoptimized build of reference.toml, made when it is not there. The folder is named by the pinned
    revisions: a pin that moves gets a build of its own."""
    import builds as maker
    with open(REFERENCE, "rb") as f:
        pin = tomllib.load(f)
    try:
        return maker.make("%s-%s-%s" % (pin["name"], pin["mdp"][:12], pin["bench"][:12]), pin["mdp"], pin["bench"])
    except maker.BuildError as e:
        raise CannotRun("the reference build: %s" % e)


def ready(folder, parts, build):
    if build:
        sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
        from lib import sides
        try:
            side = sides.Side(folder)
        except sides.SideError as e:
            raise CannotRun(str(e))
        steps = ([["ninja", "-C", side.mdp_build]] if side.mdp_build else []) + [["ninja", "-C", folder] + [NEEDED[p] for p in parts]]
        for argv in steps:
            r = subprocess.run(argv, capture_output=True, text=True)
            if r.returncode != 0:
                raise CannotRun("%s failed:\n%s" % (" ".join(argv), (r.stdout + r.stderr)[-2000:]))
    for p in parts:
        if not os.access(os.path.join(folder, NEEDED[p]), os.X_OK):
            raise CannotRun("%s has no %s (tools/builds.py makes a build folder with it)" % (folder, NEEDED[p]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("\n\n", 1)[1])
    ap.add_argument("test_build")
    ap.add_argument("--reference")
    ap.add_argument("--test-env", action="append", default=[], metavar="NAME=VALUE")
    ap.add_argument("--test-config", default="", metavar="KEYS")
    ap.add_argument("--part", default=",".join(PARTS))
    ap.add_argument("--only")
    ap.add_argument("--no-cross", action="store_true")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--no-build", action="store_true")
    a = ap.parse_args(argv)
    parts = [p for p in a.part.split(",") if p]
    if not parts or any(p not in PARTS for p in parts):
        ap.error("--part takes %s" % ", ".join(PARTS))
    if any("=" not in x for x in a.test_env):
        ap.error("--test-env takes NAME=VALUE")
    envs = {"reference": {}, "test": dict(x.split("=", 1) for x in a.test_env)}
    if a.test_config:
        envs["test"][CONFIG_ENV] = envs["test"]["MDP_HELPER_CONFIG"] = a.test_config
    only = set(a.only.split(",")) if a.only else None
    out = Out()
    try:
        builds = {"test": os.path.abspath(a.test_build), "reference": os.path.abspath(a.reference) if a.reference else reference_build()}
        for side in SIDES:
            ready(builds[side], parts, not a.no_build)
        sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
        from lib import sides
        for side in ("reference", "test"):
            print("%-9s %s %s%s" % (side, sides.describe(sides.Side(builds[side]).identity(side)), builds[side],
                                    "".join(" %s=%s" % kv for kv in envs[side].items())), flush=True)
        if "wire" in parts:
            wire(builds, envs, out, only, a.quick)
        if "peer" in parts:
            peer(builds, envs, out, only, a.quick, not a.no_cross)
        if "api" in parts:
            api(builds, envs, out, only, a.quick)
    except CannotRun as e:
        print("equal.py: cannot run: %s" % e, file=sys.stderr)
        return 2
    except (OSError, RuntimeError, subprocess.SubprocessError, SystemExit) as e:
        print("equal.py: cannot run: %s" % e, file=sys.stderr)
        return 2
    if out.differences:
        print("invariance: DIFFERS (%d lines)" % out.differences)
        return 1
    print("invariance: equal")
    return 0


if __name__ == "__main__":
    sys.exit(main())
