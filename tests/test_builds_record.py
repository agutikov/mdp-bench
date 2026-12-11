#!/usr/bin/env python3
"""test_builds_record.py: every commit of tools/builds.toml is a full commit on the main line of its checked-out repository,
and a build recorded as a patch gives the recorded tree. Reads the repositories and clones in a temporary folder; builds nothing."""
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import builds  # noqa: E402
import mdp_tree  # noqa: E402

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def git(repo, *args, env=None):
    return subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True, env=env)


def main():
    repos = {"mdp": mdp_tree.require_source(), "bench": ROOT}
    for repo in repos.values():
        if git(repo, "rev-parse", "--is-shallow-repository").stdout.strip() != "false":
            print("test_builds_record: SKIPPED, %s is not a full clone" % repo)
            return 77
    record = builds.recorded_builds()
    check(bool(record), "builds are recorded")
    for name, entry in record.items():
        check(bool(entry.get("what")) and "mdp" in entry, "%s says what it is and names a commit of mdp" % name)
        for key, repo in repos.items():
            commit = entry.get(key)
            if commit is None:
                continue
            check(re.fullmatch(r"[0-9a-f]{40}", commit) is not None, "%s.%s is a full commit: %s" % (name, key, commit))
            check(git(repo, "merge-base", "--is-ancestor", commit, "HEAD").returncode == 0,
                  "%s.%s %s is on the main line" % (name, key, commit[:12]))
            check(builds.rev(name, key) == commit, "rev prints %s.%s" % (name, key))
        if "patch" in entry:
            patch = os.path.join(ROOT, "tools", entry["patch"])
            with tempfile.TemporaryDirectory(prefix="test-builds-record-") as tmp:
                env = dict(os.environ, GIT_INDEX_FILE=os.path.join(tmp, "index"))
                ok = (git(ROOT, "read-tree", entry["bench"], env=env).returncode == 0
                      and git(ROOT, "apply", "--cached", patch, env=env).returncode == 0)
                check(ok and git(ROOT, "write-tree", env=env).stdout.strip() == entry["tree"],
                      "%s: %s on %s gives the tree %s" % (name, entry["patch"], entry["bench"][:12], entry["tree"][:12]))
            check(builds.patched(entry["taken_as"][:12]) == entry, "%s is found by the commit its takes record" % name)
            with tempfile.TemporaryDirectory(prefix="test-builds-record-") as tmp:
                dest = os.path.join(tmp, "bench")
                try:
                    builds.clone(ROOT, entry["bench"], dest, patch)
                    builds.clone(ROOT, entry["bench"], dest, patch)  # the folder is used again
                    check(git(dest, "rev-parse", "HEAD^{tree}").stdout.strip() == entry["tree"], "%s: the clone holds that tree" % name)
                except builds.BuildError as e:
                    check(False, "%s is cloned with its patch: %s" % (name, e))
    check(builds.patched("0123456789ab") is None, "another commit is no recorded build")
    try:
        builds.rev("original", "bench")
        check(False, "a commit that is not recorded is an error")
    except builds.BuildError:
        pass
    if failures:
        print("test_builds_record: %d FAILED" % len(failures))
        return 1
    print("test_builds_record: ok (%d builds)" % len(record))
    return 0


if __name__ == "__main__":
    sys.exit(main())
