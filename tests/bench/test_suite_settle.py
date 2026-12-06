#!/usr/bin/env python3
"""test_suite_settle.py: what shortens a full pass of the benchmark suite without measuring less of it, against inputs built here (no assertion reads a clock).

  * the stop rule (tools/bench/lib/settle.py): a point that settles early, late and never, a run that does not count, the counting of runs, the committed runs the
    expected pass is taken from
  * the runner: `run.py --settle` over folders that are there takes nothing more of a settled point (the real runner; no process is started), and its dry run says so
  * the suite with the stand-in runner (tests/bench/fake_runner.py, which asks the runner's own decision): points of three, four and five repeats in one directory,
    the state file, the commands, `check`, `report` and `compare` over it, a flagged run taken again, a resume, a copy of the bound that changed; the seeded defects
    `check` says no to: a repeat that is missing from a point that never settled, and an early one from a point that did
  * the runs the report never reads (tools/bench/lib/suite_reads.py): the committed manifest plans none; a manifest that puts one back is told; the verdicts held
    against the report itself: the numbers of such a run change no byte of a report, the numbers of an iperf2 run of `runs` do
  * `plan` and the budget: the upper bound, the expected pass and by how much each exceeds the budget of the manifest
"""
import contextlib
import copy
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
sys.path.insert(0, HERE)
import make_report_fixtures as mf  # noqa: E402
import make_suite_fixture as msf  # noqa: E402
import run as run_tool  # noqa: E402
import suite_cost  # noqa: E402
import test_suite as ts  # noqa: E402
from lib import aggregate as ag, noisebound as nz, runner, settle, suite_budget, suite_manifest as sm, suite_reads, suite_report_build as rb, suite_data  # noqa: E402

RUN_PY = os.path.join(ROOT, "tools", "bench", "run.py")
failures = []
checks = [0]


def check(cond, what):
    checks[0] += 1
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def bound_file(path, iops=6.0, reqresp=6.0, bulk=5.0):
    doc = {"schema": 1, "state": "made up", "method": "made up", "source": "made up",
           "classes": {"iops": {"bound_percent": iops}, "reqresp": {"bound_percent": reqresp}, "bulk": {"bound_percent": bulk}}, "points": []}
    with open(path, "w") as f:
        json.dump(doc, f)
    return path


def planned(sweep, variant, value, repeat=1):
    got = sm.selected_runs({"sweep": sweep, "only": ["variant=" + variant, "value=%s" % value, "repeat=%d" % repeat]})
    assert len(got) == 1, (sweep, variant, value, repeat, len(got))
    return got[0]


def record(base, run, rate, flags=(), failed=(), performance=True, rid=None):
    """Writes the synthetic record of a planned run under `base` (a runs directory)."""
    param, value = list(run["vary"].items())[0]
    got, bench, rec = mf.run_record(run["sweep"], run["class"], run["variant"], param, value, run["repeat"], rate, 4096, (10.0, 20.0, 30.0), 1000.0,
                                    flags=flags, failed=failed, performance=performance)
    return mf.write_run(base, run["sweep"], rid or got, bench, rec)


# ------------------------------------------------------------------------------------------------------------------------- the rule

def test_rule(tmp):
    rule = settle.Rule.load(bound_file(os.path.join(tmp, "b6.json")))
    run = planned("msgsize_iops", "unoptimized", "64B")
    for name, values, taken in (("settles early", (100.0, 101.0, 102.0, 50.0, 50.0), 3), ("settles late", (100.0, 106.1, 100.0, 106.0, 100.0), 4),
                                ("never settles", (100.0, 140.0, 101.0, 139.0, 102.0), 5)):
        check(settle.replay(rule, run, list(values)) == taken, "%s: %s takes %d repeats, got %d" % (name, values, taken, settle.replay(rule, run, list(values))))
    j = rule.judge(run, [100.0, 101.0, 102.0])
    check(j.settled and abs(j.spread - 2.0 / 101.0 * 100) < 1e-9 and "3 counted, spread 1.98 %, bound 6 %" == j.text(), "the spread is range over median: %s" % j.text())
    check(not rule.judge(run, [100.0, 100.0]).settled, "two runs never settle a point, whatever their spread")
    check(rule.judge(run, [100.0, 106.0, 100.0]).settled and not rule.judge(run, [100.0, 106.001, 100.0]).settled, "the bound itself is within")
    try:
        settle.Rule(nz.load(os.path.join(tmp, "b6.json")), 2)
        check(False, "a smallest number of 2 repeats is refused")
    except ValueError:
        check(True, "refused")
    # which runs count: from folders. The class bound or the listed point's own
    base = os.path.join(tmp, "count")
    runs = [planned("msgsize_iops", "unoptimized", "64B", k) for k in (1, 2, 3, 4)]
    record(base, runs[0], 100.0)
    record(base, runs[1], 101.0)
    record(base, runs[2], 300.0, flags=[("noisy_neighbour", "environment", "staged")])
    folders = lambda: [(n, os.path.join(base, "msgsize_iops", n)) for n in sorted(os.listdir(os.path.join(base, "msgsize_iops")))]
    j = rule.judge_folders(runs[3], folders())
    check(j.counted == 2 and not j.settled, "a flagged run does not count: %s" % j.text())
    record(base, runs[3], 100.5)
    j = rule.judge_folders(planned("msgsize_iops", "unoptimized", "64B", 5), folders())
    check(j.counted == 3 and j.settled and abs(j.spread - 1.0 / 100.5 * 100) < 1e-9, "after the fourth run three count and settle: %s" % j.text())
    base = os.path.join(tmp, "mixed")
    for k, (rate, perf) in enumerate(((100.0, True), (100.0, False), (100.0, True)), 1):
        record(base, planned("msgsize_iops", "unoptimized", "64B", k), rate, performance=perf)
    j = rule.judge_folders(runs[3], folders())
    check(j.counted == 2, "a point that has runs that are results counts only those: %s" % j.text())
    shutil.rmtree(base)
    for k in (1, 2, 3):
        record(base, planned("msgsize_iops", "unoptimized", "64B", k), 100.0, performance=False)
    check(rule.judge_folders(runs[3], folders()).settled, "a point of orientation runs only settles on them")
    shutil.rmtree(base)
    for k in (1, 2, 3):
        record(base, planned("msgsize_iops", "iperf_tcp", "64B", k), 100.0, flags=[("collector_missing", "collectors", "none")], performance=False)
    check(rule.judge_folders(planned("msgsize_iops", "iperf_tcp", "64B", 4), folders()).settled, "an iperf2 run counts with its missing collectors")
    shutil.rmtree(base)
    for k in (1, 2, 3):
        record(base, planned("msgsize_iops", "unoptimized", "64B", k), 100.0, failed=["integrity"])
    check(rule.judge_folders(runs[3], folders()).counted == 0, "a run whose verdict failed never counts")
    shutil.rmtree(base)
    for k in (1, 2, 3, 4):
        d = record(base, runs[k - 1], 100.0)
        if k == 2:
            open(os.path.join(d, "run.json"), "w").write("{")
    got = settle.Points(rule, runs, base).rows[0]
    check(got["taken"] == [1, 2, 3, 4] and not got["unjustified"] and got["judgement"].counted == 3, "a run whose record is damaged was taken and does not count: %s" % got)
    # a listed point's own bound
    doc = json.load(open(os.path.join(tmp, "b6.json")))
    doc["points"] = [{"sweep": "msgsize_iops", "variant": "unoptimized", "value": "64B", "bound_percent": 50.0}]
    json.dump(doc, open(os.path.join(tmp, "b50.json"), "w"))
    check(settle.replay(settle.Rule.load(os.path.join(tmp, "b50.json")), run, [100.0, 140.0, 101.0, 139.0, 102.0]) == 3, "a point the noise file lists is held to its own bound")
    # the committed runs of the expected pass
    results = os.path.join(tmp, "results")
    os.makedirs(results)
    with open(os.path.join(results, "msgsize_iops.runs.csv"), "w") as f:
        f.write("sweep,run_id,variant,parameter,value,repeat,state,kind,orientation_only,commit,reasons,messages_per_s,payload_gbytes_per_s\n")
        for k, v in enumerate((100, 101, 102, 103, 104), 1):
            f.write("msgsize_iops,a%d,unoptimized,size,64B,%d,complete,used,yes,c,,%d,0.1\n" % (k, k, v))
            f.write("msgsize_iops,b%d,tcp_framed,size,64B,%d,complete,excluded,yes,c,dirty_tree: x,100,0.1\n" % (k, k))
            f.write("msgsize_iops,c%d,iperf_tcp,size,64B,%d,complete,excluded,yes,c,collector_missing: a | collector_missing: b,100,0.1\n" % (k, k))
    table = settle.committed(results, "msgsize_iops")
    for variant, want in (("unoptimized", [1, 2, 3]), ("tcp_framed", [1, 2, 3, 4, 5]), ("iperf_tcp", [1, 2, 3]), ("udp_mmsg", [1, 2, 3, 4, 5])):
        got = [k for k in range(1, 6) if settle.expected_taken(rule, planned("msgsize_iops", variant, "64B", k), table)]
        check(got == want, "expected pass, %s (steady, all left out, iperf2, no committed run): repeats %s, got %s" % (variant, want, got))


# ------------------------------------------------------------------------------------------------------------------- the real runner

def test_runner(tmp):
    """`run.py --settle` on folders that are there: the points are settled, so no process is started and the repeats are reported as not taken."""
    base = os.path.join(tmp, "real")
    noise = bound_file(os.path.join(tmp, "b6r.json"))
    common = [RUN_PY, "msgsize_iops", "--only", "variant=unoptimized", "--only", "value=64B", "--runs-dir", base, "--tag", "t", "--settle", noise]
    a = run_tool.parser().parse_args(common[1:])
    r = runner.Runner(a, run_tool.load_sweep("msgsize_iops"))
    runs = r.runs()
    for run, rate in zip(runs, (100.0, 101.0, 102.0)):
        d = record(base, run, rate, rid=r.rid(run))
        check(os.path.isdir(d), "written")
    check([bool(r.settled(x)) for x in runs] == [False, False, False, True, True], "the runner settles repeats 4 and 5: %s" % [bool(r.settled(x)) for x in runs])
    p = subprocess.run([sys.executable] + common + ["--no-build", "--peer", "/nonexistent"], capture_output=True, text=True, cwd=ROOT)
    check(p.returncode == 0 and p.stdout.count("not taken: settled by 3 counted runs (spread 1.98 % within 6 %)") == 2 and "msgsize_iops: 2 not taken (settled), 3 skipped" in p.stdout,
          "a run over a settled point takes nothing: exit %d\n%s%s" % (p.returncode, p.stdout, p.stderr))
    p = subprocess.run([sys.executable] + common + ["--dry-run"], capture_output=True, text=True, cwd=ROOT)
    check(p.stdout.count("not taken: settled") == 2, "the dry run says what the folders decide: %s" % p.stdout[-600:])
    p = subprocess.run([sys.executable] + common[:-1] + [os.path.join(tmp, "absent.json")], capture_output=True, text=True, cwd=ROOT)
    check(p.returncode == 2 and "--settle" in p.stderr, "a bound that cannot be read is refused: %d %s" % (p.returncode, p.stderr))


# ------------------------------------------------------------------------------------------------------------------------- the suite

def folders_by_point(data, sweep):
    out = {}
    for info in ag.read_sweep(os.path.join(data, "runs"), sweep, True):
        b = info["bench"]
        out.setdefault((b["variant"], ag.value_text(b["parameter"], b["value"])), []).append(b["repeat"])
    return {k: sorted(v) for k, v in out.items()}


def only_data(out):
    return os.path.join(out, sorted(os.listdir(out))[-1])


def test_suite(tmp):
    f = ts.Fix(tmp, "settle")
    env = f.env(FAKE_RECORDS="1", FAKE_UNSTEADY="unoptimized/1KiB", FAKE_LATE="tcp_framed/4KiB", FAKE_FLAG_ONCE="reqresp_size")
    rc, out, err = f.go("run", "--item", "reqresp_size,msgsize_iops", env=env)
    check(rc == 0, "a pass with the stop rule: exit %d\n%s\n%s" % (rc, out[-3000:], err[-2000:]))
    data = only_data(f.out)
    doc = json.load(open(os.path.join(data, "suite.json")))
    check(doc.get("settle", {}).get("min_repeats") == 3 and os.path.isfile(os.path.join(data, "settle-noise.json"))
          and open(os.path.join(data, "settle-noise.json"), "rb").read() == open(os.path.join(ROOT, "results", "noise.json"), "rb").read(),
          "the directory holds a copy of the committed bound and its state says so: %s" % doc.get("settle"))
    cmd = open(os.path.join(data, "items", "reqresp_size", "command.txt")).read()
    check("--settle %s --settle-min 3" % os.path.join(data, "settle-noise.json") in cmd, "an item whose points may stop is given the copy: %s" % cmd)
    check("--settle" not in open(os.path.join(data, "items", "msgsize_iops", "command.txt")).read(), "an item with all_repeats is not")
    got = folders_by_point(data, "reqresp_size")
    check(got[("unoptimized", "1KiB")] == [1, 2, 3, 4, 5] and got[("tcp_framed", "4KiB")] == [1, 2, 3, 4] and got[("unoptimized", "4KiB")] == [1, 2, 3],
          "never, late and early: %s" % {k: v for k, v in got.items() if k[1] in ("1KiB", "4KiB")})
    check(all(v == [1, 2, 3, 4, 5] for v in folders_by_point(data, "msgsize_iops").values()), "every point of the item with all_repeats has five")
    st = doc["items"]["reqresp_size"]
    n = len(got)
    # three repeats a point, one more for the late point, two more for the unsteady one, one more for the point whose first run was flagged (the fourth was taken while it
    # did not count, and a run that was taken stays)
    check(st["outcome"] == "ran" and st["runs"] == 3 * n + 1 + 2 + 1 and st["not_taken"] == 5 * n - st["runs"] and len(st["aside"]) == 1,
          "the state of the item: %d points, runs %s, not taken %s, aside %s" % (n, st.get("runs"), st.get("not_taken"), len(st.get("aside", []))))
    rc, out = f.check_cmd(data)
    check(rc == 0 and "REPEATS" not in out, "check accepts points of three, four and five repeats: exit %d\n%s" % (rc, out[-1500:]))
    log = open(f.rlog).read()
    rc, out, err = f.go("run", "--resume", data, "--item", "reqresp_size,msgsize_iops", env=env)
    after = open(f.rlog).read()[len(log):]
    check(rc == 0 and not after, "a resume of a finished directory takes nothing: %d %r %s" % (rc, after, err[-800:]))
    rc, out, err = f.go_report(data)
    text = open(os.path.join(data, "report", "sections", "noise.md")).read()
    check(rc == 0 and "## Repeats a point took" in text and "| sweep | points | stopped after 3 | stopped after 4 | took all, within | took all, not within |" in text
          and "| reqresp_size | %d | %d | 2 | 0 | 1 |" % (n, n - 3) in text and "| reqresp_size | unoptimized | 1KiB | 5 | 39.22 | 6 |" in text,
          "the report says what the rule did: exit %d %s\n%s" % (rc, err[-1000:], text[-1500:]))
    table = open(os.path.join(data, "report", "tables", "reqresp_size.csv")).read()
    check(table.count("\n") > n, "the tables hold points of different repeat counts")
    p = subprocess.run([sys.executable, ts.SUITE_PY, "compare", data, data], capture_output=True, text=True)
    check(p.returncode == 0 and "reqresp_size" in p.stdout, "compare reads the directory against itself: exit %d %s" % (p.returncode, p.stderr[-800:]))
    p = subprocess.run([sys.executable, ts.SUITE_PY, "report", data, "--check"], capture_output=True, text=True)
    check(p.returncode == 0, "the report is the same when made again: %s%s" % (p.stdout[-500:], p.stderr[-500:]))
    # the seeded defects: a repeat that is not accounted for
    sweep = os.path.join(data, "runs", "reqresp_size")

    def folder(variant, value, k):
        return next(os.path.join(sweep, i["folder"]) for i in ag.read_sweep(os.path.join(data, "runs"), "reqresp_size", True)
                    if i["bench"]["variant"] == variant and ag.value_text("size", i["bench"]["value"]) == value and i["bench"]["repeat"] == k)
    for variant, value, k, words in (("unoptimized", "1KiB", 5, "repeat 5 is not taken and the runs before it do not settle the point (4 counted, spread 33.33 %"),
                                     ("unoptimized", "4KiB", 2, "repeat 2 is not taken and the runs before it do not settle the point (1 counted, no spread")):
        d = folder(variant, value, k)
        shutil.move(d, os.path.join(tmp, "gone"))
        rc, out = f.check_cmd(data)
        check(rc == 1 and "REPEATS reqresp_size: reqresp_size %s value %s: %s" % (variant, value, words) in out, "check says no to a missing repeat (%s %s r%d): exit %d\n%s" % (variant, value, k, rc, out[-900:]))
        shutil.move(os.path.join(tmp, "gone"), d)
    rc, out = f.check_cmd(data)
    check(rc == 0, "put back, the directory is accepted again")
    # the copy of the bound is part of the directory
    with open(os.path.join(data, "settle-noise.json"), "a") as g:
        g.write(" ")
    rc, out, err = f.go("run", "--resume", data, env=env)
    check(rc == 2 and "is not the noise bound the state file names" in err, "a resume with a changed copy is refused: %d %s" % (rc, err[-500:]))
    rc, out = f.check_cmd(data)
    check(rc == 1 and "REPEATS" in out and "sha256" in out, "and check says so: %d %s" % (rc, out[-600:]))
    # a pass at the smoke profile or the quick scale has one repeat and no rule
    f2 = ts.Fix(tmp, "settle_quick")
    rc, out, err = f2.go("run", "--item", "reqresp_size", "--scale", "quick", "--jobs", "1", env=f2.env(FAKE_RECORDS="1"))
    check(rc == 0 and "settle" not in json.load(open(os.path.join(only_data(f2.out), "suite.json"))), "the quick scale has no stop rule: %d %s" % (rc, err[-600:]))


def test_switch_original(tmp):
    f = ts.Fix(tmp, "original")
    rc, out, err = f.go("run", "--item", "cores_iops-original")
    check(rc == 0, "an item named runs whatever its switch: %d %s" % (rc, err[-600:]))
    rc, out, err = f.go("plan", "--group", "mdp-size")
    check(rc == 0 and "not run (off by default: --with-original)" in out, "the original is off by default: %s" % err[-600:])
    rc, out, err = f.go("plan", "--group", "mdp-size", "--with-original")
    check(rc == 0 and "off by default: --with-original" not in out, "--with-original takes it: %s" % err[-600:])


# ----------------------------------------------------------------------------------------------------------------- never read

def mutated(tmp, name, old, new):
    with open(sm.MANIFEST, encoding="utf8") as fh:
        text = fh.read()
    assert old in text, old
    path = os.path.join(tmp, name + ".toml")
    with open(path, "w", encoding="utf8") as fh:
        fh.write(text.replace(old, new, 1))
    return path


def test_never_read(tmp):
    m = sm.load()
    got = suite_reads.never_read(m)
    check(got == [], "the committed manifest plans no run the report never reads: %s" % [suite_reads.problem_text(c) for c in got])
    check(len(suite_reads.classes(m)) > 100, "every class of planned run was asked")
    seeded = (("take-b-iperf", '"variant=tcp_framed,udp_mmsg,unoptimized", "value=64B,1KiB"], dir = "noise/take-b"',
               '"variant=tcp_framed,udp_mmsg,iperf_udp,unoptimized", "value=64B,1KiB"], dir = "noise/take-b"', ("noise-take-b", "iperf_udp", "noise/take-b")),
              ("original-on", 'switch = "original"\n', "", ("cores_iops-original", "original", "runs")),
              ("sockbuf-iperf", 'only = ["variant=unoptimized,udp_mmsg"]', 'only = ["variant=unoptimized,udp_mmsg,iperf_udp"]', ("sockbuf_iops", "iperf_udp", "runs")),
              ("drift-variant", 'variant=tcp_framed", "value=64B,1KiB", "repeat=1,2,3"], dir = "drift/start"', 'variant=udp_mmsg", "value=64B,1KiB", "repeat=1,2,3"], dir = "drift/start"',
               ("drift-start", "udp_mmsg", "drift/start")))
    for name, old, new, want in seeded:
        bad = suite_reads.never_read(sm.load(mutated(tmp, name, old, new)))
        check([(c["item"], c["variant"], c["dir"]) for c in bad] == [want], "%s: the run put back is told: %s" % (name, [(c["item"], c["variant"], c["dir"]) for c in bad]))
    odd = copy.copy(m)
    odd.derives = m.derives + [{"id": "new-reader", "reader": "tools/bench/new_reader.py", "args": [], "sweeps": ["msgsize_iops"]}]
    try:
        suite_reads.never_read(odd)
        check(False, "a reader without a predicate is an error")
    except suite_reads.ReadsError as e:
        check("new_reader.py" in str(e), "a reader without a predicate is an error: %s" % e)
    # the manifest check: a sweep read for something else than its rate may not stop early
    for name, ident, why in (("recovery", "reqresp_outage", "recovery.py"), ("takea", "msgsize_iops", "noise.py"), ("load", "offered_load_iops", "overload.py")):
        with open(sm.MANIFEST, encoding="utf8") as fh:
            text = fh.read()
        at = text.index('id = "%s"\n' % ident)
        line = text.index("all_repeats = ", at)
        path = os.path.join(tmp, name + ".toml")
        with open(path, "w", encoding="utf8") as fh:
            fh.write(text[:line] + text[text.index("\n", line) + 1:])
        try:
            sm.load(path)
            check(False, "%s without all_repeats is refused" % ident)
        except sm.ManifestError as e:
            check(any("all_repeats is missing" in x and why in x and ident in x for x in e.errors), "%s without all_repeats is refused: %s" % (ident, e.errors))


def files_of(data):
    b, scratch = rb.build_into(data, sm.load())
    try:
        return {k: v for k, v in b.files.items()}
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


def test_never_read_against_report(tmp):
    """The verdicts held against the report itself: in a fixture directory that also has runs of the dropped classes, their numbers are changed and the report is made
    again, byte for byte the same; the numbers of an iperf2 run of `runs` are changed and it is not (the control)."""
    data = os.path.join(tmp, "fixture")
    msf.build(data)
    dropped, control = [], []
    for where, sweep, variant, value, sink in (("noise/take-b", "msgsize_iops", "iperf_tcp", "64B", dropped), ("noise/take-b", "msgsize_iops", "iperf_udp", "64B", dropped),
                                               ("noise/take-b", "msgsize_bulk", "iperf_tcp", "1MiB", dropped), ("noise/take-b", "cores_iops", "iperf_tcp", 4, dropped),
                                               ("runs", "msgsize_iops", "iperf_tcp", "64B", control)):
        klass = "bulk" if sweep == "msgsize_bulk" else "iops"
        param = "cores" if sweep == "cores_iops" else "size"
        for k in (1, 2, 3):
            rid, b, rec = mf.run_record(sweep, klass, variant, param, value, k, 500000.0 + k, 64, (0, 0, 0), 1000.0, flags=[("collector_missing", "collectors", "none")], performance=False)
            sink.append(mf.write_run(os.path.join(data, where), sweep, rid, b, rec))
    for k in (1, 2, 3):
        rid, b, _ = mf.run_record("cores_iops", "iops", "original", "cores", 4, k, 1.0, 64, (0, 0, 0), 1.0, performance=False,
                                  flags=[("no_verdicts", "verdicts", "none"), ("collector_missing", "collectors", "none")])
        d = mf.write_run(os.path.join(data, "runs"), "cores_iops", rid, b, None)
        with open(os.path.join(d, "result.json"), "w") as f:
            json.dump({"sender_tx_pps": 1000.0 + k}, f)
        dropped.append(d)

    def scale(folders, factor):
        for d in folders:
            p = os.path.join(d, "run.json")
            if not os.path.exists(p):
                with open(os.path.join(d, "result.json"), "w") as f:
                    json.dump({"sender_tx_pps": 7.0 * factor}, f)
                continue
            rec = json.load(open(p))
            for peer in rec["peers"]:
                for key in ("msgs_per_s", "payload_gbytes_per_s", "cpu_user_s"):
                    peer["summary"][key] *= factor
            json.dump(rec, open(p, "w"), indent=1, sort_keys=True)
    before = files_of(data)
    scale(dropped, 3.0)
    after = files_of(data)
    differ = sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))
    check(len(before) > 20 and not differ, "the numbers of a run the check calls never read change no byte of the report: %s" % differ[:8])
    scale(control, 3.0)
    last = files_of(data)
    differ = sorted(k for k in set(last) | set(after) if last.get(k) != after.get(k))
    check("derived/ceilings-iops.md" in differ, "the control: the numbers of an iperf2 run of `runs` change the ceilings: %s" % differ[:8])


# --------------------------------------------------------------------------------------------------------------------------- plan

def test_budget(tmp):
    m = sm.load()
    st = dict(sm.EXAMPLE_STATE)
    running = [i for i in m.items if sm.item_status(m, i, st)[0] == sm.RAN]
    per, upper = suite_budget.sequential(m, running)
    eper, expected = suite_budget.sequential(m, running, expected=suite_budget.Expected(m))
    check(expected < upper and sum(v[1] for v in eper.values()) < sum(v[1] for v in per.values()), "the expected pass is shorter than the upper bound: %.0f %.0f" % (expected, upper))
    check(all(eper[i["id"]] == per[i["id"]] for i in running if i.get("all_repeats") or i["kind"] != "sweep"), "an item that takes every repeat is expected to")
    check(all(eper[i["id"]][1] * 5 >= per[i["id"]][1] * 3 for i in running if i["kind"] == "sweep"), "no point is expected to stop before three repeats")
    for kept, total in ((None, upper), (suite_budget.Expected(m), expected)):
        apart = suite_budget.taken_apart(m, running, expected=kept)
        check(abs(sum(s for _, s in apart) - total - suite_budget.auto_seconds(m, running)[1]) < 1e-6 and all(s > 0 for _, s in apart),
              "the parts the pass is taken apart into add up to its seconds: %s" % apart)
    none = suite_budget.sequential(m, running, expected=suite_budget.Expected(m, os.path.join(tmp, "no-results")))[1]
    check(abs(none - upper) < 1e-6, "without committed runs the expected pass is the upper bound")
    for budget, words in ((1, "the upper bound EXCEEDS it by"), (10 ** 7, "the upper bound fits it, the expected pass fits it")):
        other = sm.Manifest(m.path, dict(m.raw, full={"budget_s": budget}), open(m.path, "rb").read())
        text = sm.format_plan(other, st)
        check(words in text, "plan holds both bounds to the budget (%d s): %s" % (budget, text[-1500:]))
    text = sm.format_plan(m, st)
    check("upper bound of the pass, every point at its largest number of repeats" in text and "expected, a point that may stop doing as its committed runs did" in text
          and "budget of the full scale: 4.0 h (`[full] budget_s`)" in text, "plan prints the two bounds and the budget: %s" % text[-1500:])
    quick = sm.format_plan(m, st, scale="quick")
    check("expected, a point" not in quick and "budget of the full scale" not in quick, "the quick plan has neither")


def test_cost_tool(tmp):
    def say(*args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = suite_cost.main(list(args))
        return rc, out.getvalue()
    rc, text = say("reads")
    check(rc == 0 and "read by nothing: 0" in text, "reads: every class of the committed manifest is read: %d %s" % (rc, text[-300:]))
    rc, text = say("replay")
    check(rc == 0 and "points whose difference exceeds their bound: 0" in text, "replay: no point the rule stops has a median beyond its bound of the median of all committed runs: %s" % text[-400:])
    m = sm.load()
    got = [(i, form, "--cpus" in argv, "--no-allocs" in argv, have) for i, form, argv, have in suite_cost.take_commands(m, "oneway_overload", "full")]
    check([g[:4] for g in got] == [("profile-oneway_overload", "full", False, False), ("profile-oneway_overload.cpus8", "short", True, True)] and all(g[4] for g in got),
          "the takes a job's items make, as the cost tool times them: %s" % got)
    for name, old, new in (("no-take", '\ntake_s = {', '\nwas_take_s = {'), ("wrong-forms", "\ntake_s = { full = ", "\ntake_s = { whole = ")):
        try:
            sm.load(mutated(tmp, name, old, new))
            check(False, "%s: a profile item without its measured seconds is refused" % name)
        except sm.ManifestError as e:
            check(any("take_s" in x for x in e.errors), "%s: a profile item without its measured seconds is refused: %s" % (name, e.errors))


def main():
    if not shutil.which("setpriv"):
        print("SKIPPED: setpriv (util-linux) is not installed")
        return 0
    with tempfile.TemporaryDirectory(prefix="bench_settle_test_", dir=os.environ.get("TMPDIR")) as tmp:
        for t in (test_rule, test_runner, test_suite, test_switch_original, test_never_read, test_never_read_against_report, test_budget, test_cost_tool):
            t(tmp)
    if failures:
        print("%d of %d checks failed" % (len(failures), checks[0]))
        return 1
    print("test_suite_settle: %d checks passed" % checks[0])
    return 0


if __name__ == "__main__":
    sys.exit(main())
