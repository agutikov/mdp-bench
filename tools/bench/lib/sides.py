"""A build of mdp_peer as a side of a comparison: what its build folder was built from.

A side is a Meson build folder that holds `src/peer/mdp_peer`: of this tree against an mdp build (the folder records both,
mdp.json), or of one source tree that holds the library and the peer together (a revision of mdp from before they were two).
What names it is read from the folder's records and the checkouts they point at; nothing is taken from the folder this tool
runs in.
"""
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BENCH = os.path.dirname(HERE)
for _p in (BENCH, os.path.join(BENCH, "..")):
    if os.path.abspath(_p) not in sys.path:
        sys.path.insert(0, os.path.abspath(_p))
import mdp_tree  # noqa: E402
from lib import runner  # noqa: E402


class SideError(Exception):
    pass


def recorded(build_dir, key):
    """A field of the folder's mdp.json (`source`: the mdp source tree, `build`: the mdp build folder), or None."""
    try:
        with open(os.path.join(build_dir, "mdp.json"), encoding="utf8") as f:
            return json.load(f).get(key) or None
    except (OSError, ValueError):
        return None


class Side:
    def __init__(self, build_dir):
        self.build_dir = os.path.abspath(build_dir)
        top = mdp_tree.source_of(self.build_dir)
        if top is None:
            raise SideError("%s is not a Meson build folder" % self.build_dir)
        lib = recorded(self.build_dir, "source")
        self.mdp_source = os.path.realpath(lib or top)
        self.bench_source = os.path.realpath(top) if lib else None  # None: one tree, its own peer
        self.mdp_build = recorded(self.build_dir, "build")
        self.peer = os.path.join(self.build_dir, "src", "peer", "mdp_peer")
        self.bench_dir = os.path.join(self.build_dir, "tools", "bench")

    def build(self, run=subprocess.run):
        """ninja on the library's build folder and on the peer: a side is never older than its sources."""
        steps = ([["ninja", "-C", self.mdp_build]] if self.mdp_build else []) + [["ninja", "-C", self.build_dir, "src/peer/mdp_peer"]]
        for argv in steps:
            r = run(argv, capture_output=True, text=True)
            if r.returncode != 0:
                raise SideError("%s failed:\n%s%s" % (" ".join(argv), r.stdout[-2000:], r.stderr[-2000:]))
        if not os.access(self.peer, os.X_OK):
            raise SideError("%s is not there" % self.peer)

    def state(self):
        """{commit, dirty, address} of the checkouts, as the runner reads them (lib/runner.py, checkout_state)."""
        lib = runner.checkout_state(self.mdp_source)
        if self.bench_source is None:
            return lib
        own = runner.checkout_state(self.bench_source)
        dirty = None if lib["dirty"] is None or own["dirty"] is None else lib["dirty"] or own["dirty"]
        return {"commit": lib["commit"], "dirty": dirty, "address": lib["address"] + "/" + own["address"]}

    def identity(self, name):
        """What ab.json says of the side: no path of the host."""
        lib = runner.checkout_state(self.mdp_source)
        own = None if self.bench_source is None else runner.checkout_state(self.bench_source)
        said = {"name": name, "mdp": lib["commit"], "bench": own["commit"] if own else None, "dirty": bool(self.state()["dirty"]),
                "address": self.state()["address"]}
        try:
            with open(os.path.join(self.build_dir, "side.json"), encoding="utf8") as f:
                said["made_with"] = json.load(f)   # tools/builds.py: Meson options, library keys, a preloaded library
        except OSError:
            pass
        else:
            # two settings of one build are two sides: a take's directory and the thresholds of a build against itself tell them apart
            said["address"] += "+" + hashlib.sha1(json.dumps(said["made_with"], sort_keys=True).encode()).hexdigest()[:8]
        return said


def describe(identity):
    """`mdp=<12> bench=<12|own>[ KEY=<what the side was made with>][ dirty]` of an identity."""
    made = identity.get("made_with") or {}
    extra = "".join(" %s=%s" % (k, ",".join(v) if isinstance(v, list) else v) for k, v in sorted(made.items()))
    return "mdp=%s bench=%s%s%s" % (identity["mdp"][:12], identity["bench"][:12] if identity["bench"] else "own", extra, " DIRTY" if identity["dirty"] else "")
