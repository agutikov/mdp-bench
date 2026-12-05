#!/usr/bin/env python3
"""test_baseline_builds.py: tools/baseline_builds.py on a repository built here: three commits (the library unchanged across two,
changed in the third) and a runs table: the page is written, `--check` finds it current, finds it stale when the table changes,
and fails when the library trees differ between the commits of the runs; a row with no commit is not a build; an unknown commit
is an unreadable input. Counts and files only: nothing reads a clock.
"""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(HERE, "..", "..", "tools")
failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("FAIL: " + what)


def run(script, *args):
    p = subprocess.run([sys.executable, os.path.join(TOOLS, script)] + list(args), capture_output=True, text=True)
    return p.returncode, p.stdout + p.stderr


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf8") as fh:
        fh.write(text)


def git(repo, *args):
    p = subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.org"] + list(args), capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(p.stderr)
    return p.stdout.strip()


def commit(repo, files, msg):
    for p, t in files.items():
        write(os.path.join(repo, p), t)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", msg)
    return git(repo, "rev-parse", "HEAD")


def runs_table(path, commits):
    rows = ["sweep,run_id,variant,parameter,value,repeat,state,kind,orientation_only,commit"]
    for i, c in enumerate(commits):
        rows.append("s1,r%d,unoptimized,size,64,%d,complete,used,yes,%s" % (i, i + 1, c))
    write(path, "\n".join(rows) + "\n")


def test_builds(tmp):
    repo = os.path.join(tmp, "repo")
    os.makedirs(repo)
    git(repo, "init", "-q")
    base = {"src/a.cc": "int a;\n", "include/h.h": "int h;\n", "tools/bench/tcp_framed.cc": "int t;\n", "README.md": "x\n"}
    c1 = commit(repo, base, "one")
    c2 = commit(repo, {"README.md": "y\n", "tools/bench/tcp_framed.cc": "int t2;\n"}, "two: docs and a baseline fix, library untouched")
    results = os.path.join(repo, "results")
    runs_table(os.path.join(results, "s1.runs.csv"), [c1[:12], c2[:12], ""])
    args = ["--repo", repo]
    rc, out = run("baseline_builds.py", *args)
    page = os.path.join(results, "baseline-builds.md")
    text = open(page, encoding="utf8").read() if os.path.exists(page) else ""
    check(rc == 0 and "**identical**" in text, "the page is written when the library trees agree: " + out)
    check(c1 in text and c2 in text and "**Reference**: commit `%s`" % c2 in text, "both commits in full and the newer one as the reference")
    lines = [l for l in text.splitlines() if l.startswith("| `")]
    check(len(lines) == 2 and lines[0].split("|")[3].strip() != lines[1].split("|")[3].strip(),
          "two builds listed (the empty commit is none), and the baselines' sources differ between them")
    rc, out = run("baseline_builds.py", *args, "--check")
    check(rc == 0, "--check finds the page current: " + out)
    write(page, text + "edited by hand\n")
    rc, out = run("baseline_builds.py", *args, "--check")
    check(rc == 1 and "stale" in out, "--check finds an edited page stale: " + out)
    rc, out = run("baseline_builds.py", *args)
    c3 = commit(repo, {"src/a.cc": "int a2;\n"}, "three: the library changes")
    runs_table(os.path.join(results, "s1.runs.csv"), [c1[:12], c3[:12]])
    rc, out = run("baseline_builds.py", *args)
    text = open(page, encoding="utf8").read()
    check(rc == 1 and "DIFFERENT" in text and "differ between the commits" in out, "differing library trees fail and say so: " + out)
    rc, out = run("baseline_builds.py", *args, "--check")
    check(rc == 1, "--check fails while the trees differ even if the page is current")
    runs_table(os.path.join(results, "s1.runs.csv"), ["0123456789ab"])
    rc, out = run("baseline_builds.py", *args)
    check(rc == 2, "a commit the history lacks is an unreadable input (status 2): %d %s" % (rc, out))


def main():
    with tempfile.TemporaryDirectory() as tmp:
        test_builds(tmp)
    if failures:
        print("%d check(s) failed" % len(failures))
        return 1
    print("test_baseline_builds: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
