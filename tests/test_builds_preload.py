#!/usr/bin/env python3
"""test_builds_preload.py: `tools/builds.py preload` makes a copy of a build folder whose peer is the original peer with a library in
LD_PRELOAD, passes the arguments on, leaves the original alone, and refuses a missing library, a folder that is no build and a name
that exists. The folder here is a stand-in (a script that prints what it was started with); nothing is compiled."""
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import builds  # noqa: E402

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def main():
    with tempfile.TemporaryDirectory(prefix="test-builds-preload-") as tmp:
        source = os.path.join(tmp, "source")
        os.makedirs(os.path.join(source, "src", "peer"))
        peer = os.path.join(source, "src", "peer", "mdp_peer")
        with open(peer, "w") as f:
            f.write('#!/bin/sh\necho "preload=$LD_PRELOAD args=$*"\n')
        os.chmod(peer, 0o755)
        with open(os.path.join(source, "mdp.json"), "w") as f:
            f.write("{}\n")
        library = os.path.join(tmp, "lib with space.so")
        open(library, "w").close()
        root = os.path.join(tmp, "root")
        build = builds.preload("alloc", source, library, root)
        check(build == os.path.join(root, "alloc", "bench-release"), "the folder is ROOT/NAME/bench-release: " + build)
        out = subprocess.run([os.path.join(build, "src", "peer", "mdp_peer"), "--x", "a b"], capture_output=True, text=True)
        check(out.stdout.strip() == "preload=%s args=--x a b" % library, "the peer runs with the library preloaded and its arguments: " + out.stdout + out.stderr)
        check(os.path.isfile(os.path.join(build, "mdp.json")), "the records of the folder are copied")
        with open(peer) as f:
            check("preload" in f.read(), "the original peer is untouched")
        for what, args, text in (("a name that exists", ("alloc", source, library, root), "exists"),
                                 ("a missing library", ("other", source, os.path.join(tmp, "none.so"), root), "is not there"),
                                 ("a folder with no peer", ("third", tmp, library, root), "not a build folder")):
            try:
                builds.preload(*args)
                check(False, what + " is refused")
            except builds.BuildError as e:
                check(text in str(e), what + " is refused with its reason: " + str(e))
    if failures:
        print("test_builds_preload: %d FAILED" % len(failures))
        return 1
    print("test_builds_preload: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
