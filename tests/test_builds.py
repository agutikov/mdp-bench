#!/usr/bin/env python3
"""test_builds.py: tools/builds.py makes a build folder of clean clones at the checked-out commits of both repositories,
with the three programs, names it by those commits, uses it again, and refuses a folder that holds something else. Compiles
both trees (suite heavy)."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import mdp_tree  # noqa: E402

BUILDS = os.path.join(ROOT, "tools", "builds.py")

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def head(repo, rev="HEAD"):
    return subprocess.run(["git", "-C", repo, "rev-parse", rev], check=True, capture_output=True, text=True).stdout.strip()


def make(*args):
    return subprocess.run([sys.executable, BUILDS] + list(args), capture_output=True, text=True, timeout=1500)


def main():
    lib = mdp_tree.require_source()
    with tempfile.TemporaryDirectory(prefix="test-builds-") as tmp:
        args = ("make", "head", "--mdp", "HEAD", "--bench", "HEAD", "--root", tmp)
        r = make(*args)
        build = os.path.join(tmp, "head", "mdp-bench", "build", "bench-release")
        check(r.returncode == 0 and r.stdout.strip() == "head mdp=%s bench=%s build=%s" % (head(lib)[:12], head(ROOT)[:12], build),
              "make prints the commits and the folder (exit %d): %s" % (r.returncode, r.stdout[-400:] + r.stderr[-1500:]))
        for program in ("src/peer/mdp_peer", "tests/helper_peer", "tests/invariance_driver"):
            check(os.access(os.path.join(build, program), os.X_OK), program + " is built")
        r2 = make(*args)
        check(r2.returncode == 0 and r2.stdout == r.stdout, "a second make uses the folder: " + r2.stderr[-400:])
        r = make("show", build)
        check(r.returncode == 0 and ("bench=%s" % head(ROOT)[:12]) in r.stdout, "show names a build folder: " + r.stdout + r.stderr)
        r = make("make", "head", "--mdp", "HEAD~1", "--bench", "HEAD", "--root", tmp)
        check(r.returncode == 1 and "remove the folder or take another name" in r.stderr, "a folder at another revision is refused: " + r.stderr[-400:])
        with open(os.path.join(tmp, "head", "mdp-bench", "README.md"), "a") as f:
            f.write("changed\n")
        r = make(*args)
        check(r.returncode == 1 and "changed tracked files" in r.stderr, "a folder with a changed tracked file is refused: " + r.stderr[-400:])
        r = make("make", "other", "--mdp", "HEAD", "--root", tmp)
        check(r.returncode == 1 and "holds no peer of its own" in r.stderr, "a library revision without a peer needs --bench: " + r.stderr[-400:])
    if failures:
        print("test_builds: %d FAILED" % len(failures))
        return 1
    print("test_builds: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
