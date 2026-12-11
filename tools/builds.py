#!/usr/bin/env python3
"""builds.py: builds of the library and its peer side by side, each of clean clones at given revisions.

  tools/builds.py make NAME --mdp REV [--bench REV] [--mdp-option KEY=VALUE ...] [--bench-option KEY=VALUE ...] [--mutations]
                       [--root DIR] [--mdp-repo DIR] [--bench-repo DIR]
  tools/builds.py show BUILD_DIR
  tools/builds.py rev NAME mdp|bench
  tools/builds.py preload NAME --from BUILD_DIR --lib LIBRARY [--root DIR]
  tools/builds.py config NAME --from BUILD_DIR --config KEYS [--root DIR]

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

`config` makes ROOT/NAME/bench-release in the same way, with a `src/peer/mdp_peer` that starts the peer of BUILD_DIR with the
library keys KEYS (`key=value` separated by `;`) added to its `--config`, over a key the harness gave there: the same build at another
setting of the library, as a side of a comparison.

--mdp-option gives the library's build a Meson option (`sender_window=map`), --bench-option the build of this repository
(`allocator=tcmalloc`: the allocator linked into the peer); both need --bench.

What a side was made with, beyond its revisions, is written to `side.json` in its build folder and is part of its name in the takes.

`rev` prints a commit of a build recorded in tools/builds.toml. A --bench commit that is recorded there as `taken_as` and is
not in the repository is made again: the recorded commit of the main line with the recorded patch, committed in the clone.

A folder that exists is used again when its clones are at the revisions asked for and have no changed tracked file, else
`make` stops: remove it or take another name. --mutations builds both with -Dmutations=true (a deliberately wrong build,
switched on by the environment variable MDP_MUTATION; needs --bench).
"""
import argparse
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tomllib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
for _p in (HERE, os.path.join(HERE, "bench")):
    sys.path.insert(0, _p)
import mdp_tree  # noqa: E402
from lib import sides  # noqa: E402

DEFAULT_ROOT = os.path.join(ROOT, "build", "sides")
RECORD = os.path.join(HERE, "builds.toml")
# the author and the date of a commit made of a recorded patch: the same inputs give the same commit
PATCHED_AS = {"GIT_AUTHOR_NAME": "builds.py", "GIT_AUTHOR_EMAIL": "builds@localhost", "GIT_COMMITTER_NAME": "builds.py",
              "GIT_COMMITTER_EMAIL": "builds@localhost", "GIT_AUTHOR_DATE": "@0 +0000", "GIT_COMMITTER_DATE": "@0 +0000"}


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


def recorded_builds(path=RECORD):
    """{name: entry} of tools/builds.toml."""
    with open(path, "rb") as f:
        return tomllib.load(f)


def rev(name, key, path=RECORD):
    """The commit `key` (mdp or bench) of a recorded build."""
    entry = recorded_builds(path).get(name)
    if entry is None or key not in entry:
        raise BuildError("%s records no %s commit of a build %r" % (path, key, name))
    return entry[key]


def patched(commit, path=RECORD):
    """The recorded build whose `taken_as` begins with `commit` (7 characters or more), or None."""
    for entry in recorded_builds(path).values():
        if len(commit) >= 7 and entry.get("taken_as", "").startswith(commit):
            return entry
    return None


def clone(repo, commit, dest, patch=None):
    """A clone of `repo` at `commit`, detached, with no changed tracked file; with `patch`, one commit of it on top."""
    if not os.path.isdir(os.path.join(dest, ".git")):
        run(["git", "clone", "-q", "--no-checkout", repo, dest])
        git(dest, "fetch", "-q", repo, commit)
        git(dest, "checkout", "-q", "--detach", commit)
        if patch:
            git(dest, "apply", "--index", patch)
            run(["git", "-C", dest, "-c", "commit.gpgsign=false", "commit", "-q", "--no-verify", "-m", os.path.basename(patch)],
                env=dict(os.environ, **PATCHED_AS))
    at = git(dest, "rev-parse", "HEAD^" if patch else "HEAD")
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


def same_options(build, record, asked, flag):
    """Writes into the file `record` the options a build folder is asked with; stops when `build` was configured with others."""
    text = "".join(o + "\n" for o in asked)
    if os.path.isfile(os.path.join(build, "build.ninja")):
        with open(record, encoding="utf8") if os.path.isfile(record) else io.StringIO() as f:
            if f.read() != text:
                raise BuildError("%s was configured with other %s values: remove the folder or take another name" % (build, flag))
    os.makedirs(os.path.dirname(record), exist_ok=True)
    with open(record, "w", encoding="utf8") as f:
        f.write(text)


def write_side(build, **said):
    """side.json of a build folder: what it was made with beyond the revisions (lib/sides.py reads it)."""
    path = os.path.join(build, "side.json")
    doc = {}
    if os.path.isfile(path):
        with open(path, encoding="utf8") as f:
            doc = json.load(f)
    doc.update({k: v for k, v in said.items() if v})
    if doc:
        with open(path, "w", encoding="utf8") as f:
            json.dump(doc, f, sort_keys=True)
            f.write("\n")


def make(name, mdp_rev, bench_rev=None, mutations=False, root=DEFAULT_ROOT, mdp_repo=None, bench_repo=ROOT, mdp_options=(), bench_options=()):
    """The build folder."""
    mdp_repo = mdp_repo or mdp_tree.source()
    if mdp_repo is None:
        raise BuildError("the mdp repository is not found: --mdp-repo DIR (or MDP_SOURCE)")
    top = os.path.abspath(os.path.join(root, name))
    commit = git(mdp_repo, "rev-parse", "--verify", mdp_rev + "^{commit}")
    own_peer = has(mdp_repo, commit, "src/peer/meson.build")
    lib_source = os.path.join(top, "mdp")
    options = ["-Dmutations=true"] if mutations else []
    mdp_options, bench_options = sorted(mdp_options), sorted(bench_options)
    for flag, given in (("--mdp-option", mdp_options), ("--bench-option", bench_options)):
        if any("=" not in o for o in given):
            raise BuildError("%s takes KEY=VALUE: %s" % (flag, " ".join(given)))
        if given and bench_rev is None:
            raise BuildError("%s needs --bench REV" % flag)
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
        patch = None
        try:
            bench_commit = git(bench_repo, "rev-parse", "--verify", bench_rev + "^{commit}")
        except BuildError:
            entry = patched(bench_rev)
            if entry is None:
                raise
            bench_commit, patch = entry["bench"], os.path.join(HERE, entry["patch"])
        clone(mdp_repo, commit, lib_source)
        lib = os.path.join(top, "mdp-build")
        quiet = [] if own_peer else ["-Dtests=false", "-Dexamples=false"]
        source = os.path.join(top, "mdp-bench")
        build = os.path.join(source, "build", "bench-release")
        same_options(lib, os.path.join(top, "mdp-options"), mdp_options, "--mdp-option")
        same_options(build, os.path.join(top, "bench-options"), bench_options, "--bench-option")
        configure(lib, lib_source, *quiet, *options, *["-D" + o for o in mdp_options])
        run(["ninja", "-C", lib] + (["src/mdp/libmdp.so"] if own_peer else []))
        clone(bench_repo, bench_commit, source, patch)
        configure(build, source, "-Dmdp_build=" + lib, *options, *["-D" + o for o in bench_options])
        targets = ["src/peer/mdp_peer", "tests/helper_peer"]
        if has(bench_repo, bench_commit, "tools/invariance/driver.cc"):
            targets.append("tests/invariance_driver")
        run(["ninja", "-C", build] + targets)
        write_side(build, mdp_options=mdp_options, bench_options=bench_options)
    for dest in (lib_source, os.path.join(top, "mdp-bench")):
        if os.path.isdir(os.path.join(dest, ".git")):
            unchanged(dest)  # the build changed no tracked file
    return build


def wrap(name, source, root, text):
    """The build folder ROOT/NAME/bench-release: a copy of `source` whose `src/peer/mdp_peer` is the script `text(peer of source)`."""
    source = os.path.abspath(source)
    peer = os.path.join(source, "src", "peer", "mdp_peer")
    if not os.access(peer, os.X_OK):
        raise BuildError("%s is not a build folder with a peer" % source)
    top = os.path.abspath(os.path.join(root, name))
    build = os.path.join(top, "bench-release")
    if os.path.exists(top):
        raise BuildError("%s exists: remove the folder or take another name" % top)
    shutil.copytree(source, build, symlinks=True)
    wrapper = os.path.join(build, "src", "peer", "mdp_peer")
    os.remove(wrapper)
    with open(wrapper, "w", encoding="utf8") as f:
        f.write(text(peer))
    os.chmod(wrapper, 0o755)
    return build


def preload(name, source, library, root=DEFAULT_ROOT):
    """The build folder ROOT/NAME/bench-release: a copy of `source` whose peer runs the peer of `source` with `library` preloaded."""
    library = os.path.abspath(library)
    if not os.path.isfile(library):
        raise BuildError("%s is not there" % library)
    build = wrap(name, source, root, lambda peer: "#!/bin/sh\n# mdp_peer of %s with %s preloaded (tools/builds.py preload)\nexec env LD_PRELOAD=%s %s \"$@\"\n" % (
        os.path.abspath(source), library, shlex.quote(library), shlex.quote(peer)))
    write_side(build, preload=os.path.basename(library))
    return build


WITH_CONFIG = """#!/usr/bin/env python3
# mdp_peer with library keys added to its --config (tools/builds.py config)
import os
import sys

PEER = %r
KEYS = %r


def pairs(text):
    return [p.strip() for p in text.replace(",", ";").replace("\\n", ";").split(";") if p.strip()]


def added(given):
    names = {p.split("=")[0].strip() for p in pairs(KEYS)}
    return ";".join([p for p in pairs(given) if p.split("=")[0].strip() not in names] + pairs(KEYS))


args = sys.argv[1:]
for i, a in enumerate(args):
    if a == "--config" and i + 1 < len(args):
        args[i + 1] = added(args[i + 1])
        break
    if a.startswith("--config="):
        args[i] = "--config=" + added(a[len("--config="):])
        break
else:
    args += ["--config", added("")]
os.execv(PEER, [PEER] + args)
"""


def config(name, source, keys, root=DEFAULT_ROOT):
    """The build folder ROOT/NAME/bench-release: a copy of `source` whose peer runs the peer of `source` with the library keys `keys` added."""
    parts = [p.strip() for p in keys.replace(",", ";").split(";") if p.strip()]
    if not parts or any("=" not in p for p in parts):
        raise BuildError("--config takes key=value pairs separated by ';': %r" % keys)
    text = ";".join(parts)
    build = wrap(name, source, root, lambda peer: WITH_CONFIG % (peer, text))
    write_side(build, config=text)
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
    m.add_argument("--mdp-option", action="append", default=[], metavar="KEY=VALUE")
    m.add_argument("--bench-option", action="append", default=[], metavar="KEY=VALUE")
    m.add_argument("--root", default=DEFAULT_ROOT)
    m.add_argument("--mdp-repo")
    m.add_argument("--bench-repo", default=ROOT)
    pl = sub.add_parser("preload")
    pl.add_argument("name")
    pl.add_argument("--from", dest="source", required=True, metavar="BUILD_DIR")
    pl.add_argument("--lib", required=True, metavar="LIBRARY")
    pl.add_argument("--root", default=DEFAULT_ROOT)
    c = sub.add_parser("config")
    c.add_argument("name")
    c.add_argument("--from", dest="source", required=True, metavar="BUILD_DIR")
    c.add_argument("--config", required=True, metavar="KEYS")
    c.add_argument("--root", default=DEFAULT_ROOT)
    s = sub.add_parser("show")
    s.add_argument("build_dir")
    r = sub.add_parser("rev")
    r.add_argument("name")
    r.add_argument("repository", choices=("mdp", "bench"))
    a = ap.parse_args(argv)
    try:
        if a.command == "make":
            build = make(a.name, a.mdp, a.bench, a.mutations, os.path.abspath(a.root), a.mdp_repo and os.path.abspath(a.mdp_repo), os.path.abspath(a.bench_repo), a.mdp_option, a.bench_option)
            print(line(a.name, build))
        elif a.command == "config":
            print(line(a.name, config(a.name, a.source, a.config, os.path.abspath(a.root))))
        elif a.command == "preload":
            print(line(a.name, preload(a.name, a.source, a.lib, os.path.abspath(a.root))))
        elif a.command == "rev":
            print(rev(a.name, a.repository))
        else:
            print(line(os.path.basename(os.path.abspath(a.build_dir)), a.build_dir))
    except (BuildError, sides.SideError) as e:
        print("builds.py: %s" % e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
