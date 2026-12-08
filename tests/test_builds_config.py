#!/usr/bin/env python3
"""test_builds_config.py: `tools/builds.py config` makes a copy of a build folder whose peer is the original peer with library keys
added to its --config (over a key given there, as one --config), names the keys in side.json, refuses a text that is no key=value
list; and a side's name and address say what it was made with. The folder here is a stand-in (a script that prints its
arguments); nothing is compiled."""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "tools", "bench"))
import builds  # noqa: E402
from lib import sides  # noqa: E402

failures = []


def check(cond, what):
    if not cond:
        failures.append(what)
        print("FAILED: " + what)


def main():
    with tempfile.TemporaryDirectory(prefix="test-builds-config-") as tmp:
        source = os.path.join(tmp, "source")
        os.makedirs(os.path.join(source, "src", "peer"))
        peer = os.path.join(source, "src", "peer", "mdp_peer")
        with open(peer, "w") as f:
            f.write('#!/bin/sh\nfor a in "$@"; do echo "[$a]"; done\n')
        os.chmod(peer, 0o755)
        root = os.path.join(tmp, "root")
        build = builds.config("set", source, "send_wait=no_gather, checksum=off", root)
        wrapper = os.path.join(build, "src", "peer", "mdp_peer")

        def run(*args):
            return subprocess.run([wrapper] + list(args), capture_output=True, text=True).stdout.split()

        check(run("--x") == ["[--x]", "[--config]", "[send_wait=no_gather;checksum=off]"], "without a --config the keys are one: %s" % run("--x"))
        got = run("--config", "checksum=crc32c;latency_histograms=true", "--y")
        check(got == ["[--config]", "[latency_histograms=true;send_wait=no_gather;checksum=off]", "[--y]"],
              "the keys join the --config given and replace its own: %s" % got)
        got = run("--config=block_size=4K,send_wait=fixed_sleep")
        check(got == ["[--config=block_size=4K;send_wait=no_gather;checksum=off]"], "the form with '=' too: %s" % got)
        with open(os.path.join(build, "side.json")) as f:
            made = json.load(f)
        check(made == {"config": "send_wait=no_gather;checksum=off"}, "side.json names the keys: %s" % made)
        name = sides.describe({"mdp": "a" * 40, "bench": "b" * 40, "dirty": False, "made_with": made})
        check(name == "mdp=aaaaaaaaaaaa bench=bbbbbbbbbbbb config=send_wait=no_gather;checksum=off", "the side is called by them: " + name)
        name = sides.describe({"mdp": "a" * 40, "bench": None, "dirty": True,
                               "made_with": {"mdp_options": ["sender_window=map"], "bench_options": ["allocator=tcmalloc"]}})
        check(name == "mdp=aaaaaaaaaaaa bench=own bench_options=allocator=tcmalloc mdp_options=sender_window=map DIRTY", "and by the options: " + name)
        for what, kw in (("a bench option without '='", {"bench_rev": "HEAD", "bench_options": ["allocator"]}),
                         ("a bench option without --bench", {"bench_options": ["allocator=tcmalloc"]})):
            try:
                builds.make("bad", "HEAD", root=root, mdp_repo=ROOT, **kw)
                check(False, what + " is refused")
            except builds.BuildError as e:
                check("--bench-option" in str(e), what + " is refused with its reason: " + str(e))
        for what, keys in (("no pairs", " "), ("a word without '='", "send_wait")):
            try:
                builds.config("bad", source, keys, root)
                check(False, what + " is refused")
            except builds.BuildError as e:
                check("key=value" in str(e), what + " is refused with its reason: " + str(e))
    if failures:
        print("test_builds_config: %d FAILED" % len(failures))
        return 1
    print("test_builds_config: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
