#!/usr/bin/env python3
"""mdp_tree.py: where the mdp library that this repository measures is, as a source tree and as a Meson build folder.

  tools/mdp_tree.py source [BUILD_DIR]     print the source tree
  tools/mdp_tree.py build [BUILD_DIR]      print the build folder
  tools/mdp_tree.py describe MDP_BUILD     print the source tree, the `mutations` option, the sanitizer, the real path and the
                                           `allocator` option of an mdp build folder

A build folder of this repository records both in `mdp.json` (written by meson.build from -Dmdp_build / -Dmdp_source). A tool asks, in
this order: the mdp.json of the build folder it was given; the environment (MDP_SOURCE, MDP_BUILD); the mdp.json of `build/` here;
a checkout named `mdp` next to this repository. The source of a build folder alone is read from Meson's own record in it.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SIBLING = os.path.abspath(os.path.join(ROOT, "..", "mdp"))


def _json(path):
    try:
        with open(path, encoding="utf8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def source_of(mdp_build):
    """The source tree of an mdp build folder, from meson-info; None when the folder is not one."""
    info = _json(os.path.join(mdp_build, "meson-info", "meson-info.json"))
    return info["directories"]["source"] if info else None


def _recorded(build_dir, key):
    doc = _json(os.path.join(build_dir, "mdp.json")) if build_dir else None
    return (doc or {}).get(key) or None


def build(build_dir=None):
    """The mdp build folder, or None."""
    found = _recorded(build_dir, "build") or os.environ.get("MDP_BUILD") or _recorded(os.path.join(ROOT, "build"), "build")
    if not found and os.path.isdir(os.path.join(SIBLING, "build", "meson-info")):
        found = os.path.join(SIBLING, "build")
    return os.path.abspath(found) if found else None


def source(build_dir=None):
    """The mdp source tree, or None."""
    found = _recorded(build_dir, "source") or os.environ.get("MDP_SOURCE")
    if not found and os.environ.get("MDP_BUILD"):
        found = source_of(os.environ["MDP_BUILD"])
    found = found or _recorded(os.path.join(ROOT, "build"), "source")
    if not found and os.path.isfile(os.path.join(SIBLING, "include", "mdp", "context.h")):
        found = SIBLING
    return os.path.abspath(found) if found else None


def require_source(*parts):
    """A path inside the mdp source tree; ends the program with the way to name one when there is none."""
    top = source()
    if top is None:
        raise SystemExit("mdp source tree not found: set MDP_SOURCE (or MDP_BUILD), or check mdp out next to this repository")
    return os.path.join(top, *parts)


def describe(mdp_build):
    top = source_of(mdp_build)
    if top is None:
        raise SystemExit("%s is not a Meson build folder (no meson-info/meson-info.json)" % mdp_build)
    options = {o["name"]: o["value"] for o in _json(os.path.join(mdp_build, "meson-info", "intro-buildoptions.json")) or []}
    sanitize = options.get("b_sanitize") or "none"
    if isinstance(sanitize, list):
        sanitize = ",".join(sanitize) or "none"
    return top, bool(options.get("mutations")), sanitize, options.get("allocator") or "system"


def main(argv):
    if len(argv) >= 1 and argv[0] in ("source", "build"):
        found = (source if argv[0] == "source" else build)(argv[1] if len(argv) > 1 else None)
        if found is None:
            raise SystemExit("mdp %s not found" % argv[0])
        print(found)
        return 0
    if len(argv) == 2 and argv[0] == "describe":
        top, mutations, sanitize, allocator = describe(argv[1])
        print(top)
        print("true" if mutations else "false")
        print(sanitize)
        print(os.path.realpath(argv[1]))
        print(allocator)
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
