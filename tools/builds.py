#!/usr/bin/env python3
"""builds.py: builds of the library and its peer side by side, each of clean clones at given revisions.

  tools/builds.py make NAME --mdp REV [--bench REV] [--mutations] [--root DIR] [--mdp-repo DIR] [--bench-repo DIR]
  tools/builds.py show BUILD_DIR
  tools/builds.py preload NAME --from BUILD_DIR --lib LIBRARY [--root DIR]

`make` clones the repositories under ROOT/NAME/ (default build/sides/, git-ignored), checks the revisions out detached,
builds release and prints one line

    NAME mdp=<commit> bench=<commit|own> build=<build folder>

The build folder holds `src/peer/mdp_peer`, `tests/helper_peer` and, when the revision of this repository has it,
`tests/invariance_driver`: what `run.py --ab`, `tools/invariance/equal.py` and `tools/invariance/run.py` take.

With --bench the library of --mdp is built in ROOT/NAME/mdp-build and this repository at --bench against it
(ROOT/NAME/mdp-bench/build/bench-release). Without --bench the revision of mdp is one that holds its own peer (before the
two were two repositories: it has tools/bench_build.sh and src/peer/) and is built with its own script: `bench=own`. Such a
revision can also be given with --bench; then only its library is built and the peer is that of --bench.

`preload` makes ROOT/NAME/bench-release from a copy of the build folder BUILD_DIR whose `src/peer/mdp_peer` is a script that
starts the peer of BUILD_DIR with LIBRARY in LD_PRELOAD (an allocator, for instance): the same code with another allocator, as a
side of a comparison, nothing built and nothing in the sources changed. LIBRARY must exist; the copy is not rebuilt, so it is
taken with `--no-build`.

A folder that exists is used again when its clones are at the revisions asked for and have no changed tracked file, else
`make` stops: remove it or take another name. --mutations builds both with -Dmutations=true (a deliberately wrong build,
switched on by the environment variable MDP_MUTATION; needs --bench).
"""
import argparse
import os
import shlex
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
for _p in (HERE, os.path.join(HERE, "bench")):
    sys.path.insert(0, _p)
import mdp_tree  # noqa: E402
from lib import sides  # noqa: E402

DEFAULT_ROOT = os.path.join(ROOT, "build", "sides")


class BuildError(Exception):
    pass


def run(argv, **kw):
    r = subprocess.run(argv, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise BuildError("%s failed with status %d:\n%s%s" % (" ".join(argv), r.returncode, r.stdout[-3000:], r.stderr[-3000:]))
    return r.stdout


def git(repo, *args):
    return run(["git", "-C", repo] + list(args)).strip()


def has(repo, commit, path):
    return subprocess.run(["git", "-C", repo, "cat-file", "-e", "%s:%s" % (commit, path)], capture_output=True).returncode == 0


def clone(repo, commit, dest):
    """A clone of `repo` at `commit`, detached, with no changed tracked file."""
    if not os.path.isdir(os.path.join(dest, ".git")):
        run(["git", "clone", "-q", "--no-checkout", repo, dest])
        git(dest, "fetch", "-q", repo, commit)
        git(dest, "checkout", "-q", "--detach", commit)
    at = git(dest, "rev-parse", "HEAD")
    if at != commit:
        raise BuildError("%s is at %s, not at %s: remove the folder or take another name" % (dest, at[:12], commit[:12]))
    unchanged(dest)


def unchanged(dest):
    changed = git(dest, "status", "--porcelain", "--untracked-files=no")
    if changed:
        raise BuildError("%s has changed tracked files:\n%s" % (dest, changed))


def configure(build, source, *options):
    if not os.path.isfile(os.path.join(build, "build.ninja")):
        run(["meson", "setup", build, source, "--buildtype=release"] + list(options))


def make(name, mdp_rev, bench_rev=None, mutations=False, root=DEFAULT_ROOT, mdp_repo=None, bench_repo=ROOT):
    """The build folder."""
    mdp_repo = mdp_repo or mdp_tree.source()
    if mdp_repo is None:
        raise BuildError("the mdp repository is not found: --mdp-repo DIR (or MDP_SOURCE)")
    top = os.path.abspath(os.path.join(root, name))
    commit = git(mdp_repo, "rev-parse", "--verify", mdp_rev + "^{commit}")
    own_peer = has(mdp_repo, commit, "src/peer/meson.build")
    lib_source = os.path.join(top, "mdp")
    options = ["-Dmutations=true"] if mutations else []
    if bench_rev is None:
        if not own_peer:
            raise BuildError("%s of mdp holds no peer of its own: give --bench REV" % mdp_rev)
        if mutations:
            raise BuildError("--mutations needs --bench REV")
        clone(mdp_repo, commit, lib_source)
        env = {k: v for k, v in os.environ.items() if k not in ("BUILDTYPE", "BENCH_CPP_ARGS")}
        peer = run([os.path.join(lib_source, "tools", "bench_build.sh")], env=env).strip().splitlines()[-1]
        build = os.path.dirname(os.path.dirname(os.path.dirname(peer)))
        run(["ninja", "-C", build, "tests/helper_peer"])
    else:
        bench_commit = git(bench_repo, "rev-parse", "--verify", bench_rev + "^{commit}")
        clone(mdp_repo, commit, lib_source)
        lib = os.path.join(top, "mdp-build")
        quiet = [] if own_peer else ["-Dtests=false", "-Dexamples=false"]
        configure(lib, lib_source, *quiet, *options)
        run(["ninja", "-C", lib] + (["src/mdp/libmdp.so"] if own_peer else []))
        source = os.path.join(top, "mdp-bench")
        clone(bench_repo, bench_commit, source)
        build = os.path.join(source, "build", "bench-release")
        configure(build, source, "-Dmdp_build=" + lib, *options)
        targets = ["src/peer/mdp_peer", "tests/helper_peer"]
        if has(bench_repo, bench_commit, "tools/invariance/driver.cc"):
            targets.append("tests/invariance_driver")
        run(["ninja", "-C", build] + targets)
    for dest in (lib_source, os.path.join(top, "mdp-bench")):
        if os.path.isdir(os.path.join(dest, ".git")):
            unchanged(dest)  # the build changed no tracked file
    return build


def preload(name, source, library, root=DEFAULT_ROOT):
    """The build folder ROOT/NAME/bench-release: a copy of `source` whose peer runs the peer of `source` with `library` preloaded."""
    source, library = os.path.abspath(source), os.path.abspath(library)
    peer = os.path.join(source, "src", "peer", "mdp_peer")
    if not os.access(peer, os.X_OK):
        raise BuildError("%s is not a build folder with a peer" % source)
    if not os.path.isfile(library):
        raise BuildError("%s is not there" % library)
    top = os.path.abspath(os.path.join(root, name))
    build = os.path.join(top, "bench-release")
    if os.path.exists(top):
        raise BuildError("%s exists: remove the folder or take another name" % top)
    shutil.copytree(source, build, symlinks=True)
    wrapper = os.path.join(build, "src", "peer", "mdp_peer")
    os.remove(wrapper)
    with open(wrapper, "w", encoding="utf8") as f:
        f.write("#!/bin/sh\n# mdp_peer of %s with %s preloaded (tools/builds.py preload)\nexec env LD_PRELOAD=%s %s \"$@\"\n" % (source, library, shlex.quote(library), shlex.quote(peer)))
    os.chmod(wrapper, 0o755)
    return build


def line(name, build):
    side = sides.Side(build)
    return "%s %s build=%s" % (name, sides.describe(side.identity(name)), side.build_dir)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0], formatter_class=argparse.RawDescriptionHelpFormatter, epilog="\n".join(__doc__.split("\n")[2:]))
    sub = ap.add_subparsers(dest="command", required=True)
    m = sub.add_parser("make")
    m.add_argument("name")
    m.add_argument("--mdp", required=True, metavar="REV")
    m.add_argument("--bench", metavar="REV")
    m.add_argument("--mutations", action="store_true")
    m.add_argument("--root", default=DEFAULT_ROOT)
    m.add_argument("--mdp-repo")
    m.add_argument("--bench-repo", default=ROOT)
    pl = sub.add_parser("preload")
    pl.add_argument("name")
    pl.add_argument("--from", dest="source", required=True, metavar="BUILD_DIR")
    pl.add_argument("--lib", required=True, metavar="LIBRARY")
    pl.add_argument("--root", default=DEFAULT_ROOT)
    s = sub.add_parser("show")
    s.add_argument("build_dir")
    a = ap.parse_args(argv)
    try:
        if a.command == "make":
            build = make(a.name, a.mdp, a.bench, a.mutations, os.path.abspath(a.root), a.mdp_repo and os.path.abspath(a.mdp_repo), os.path.abspath(a.bench_repo))
            print(line(a.name, build))
        elif a.command == "preload":
            print(line(a.name, preload(a.name, a.source, a.lib, os.path.abspath(a.root))))
        else:
            print(line(os.path.basename(os.path.abspath(a.build_dir)), a.build_dir))
    except (BuildError, sides.SideError) as e:
        print("builds.py: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
