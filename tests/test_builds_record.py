#!/usr/bin/env python3
"""test_builds_record.py: every commit of tools/builds.toml is a full commit on the main line of its checked-out repository.
Reads the repositories; builds nothing."""
import os
import re
import subprocess
import sys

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
