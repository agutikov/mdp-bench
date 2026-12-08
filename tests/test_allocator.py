#!/usr/bin/env python3
"""test_allocator.py ALLOCATOR PROGRAM...: the allocator of the build (meson option `allocator`) is the one the process uses.

Each PROGRAM is started with `--help`, the dynamic loader told to resolve every reference at once and to say where each one went
(LD_BIND_NOW, LD_DEBUG=bindings): every reference to malloc, free, calloc and realloc, from any object of the process, must go to the
library of ALLOCATOR (the C library for `system`). That a library is among the loaded ones says nothing of this: a linker that drops
an unreferenced library leaves the C library's functions, and one searched after the C library is loaded and not used. The same
reading is held against the wrong expectation, where it has to fail.
"""
import os
import re
import subprocess
import sys

LIBRARIES = {"system": "libc.so", "jemalloc": "libjemalloc.so", "tcmalloc": "libtcmalloc_minimal.so", "mimalloc": "libmimalloc.so"}
FUNCTIONS = ("malloc", "free", "calloc", "realloc")
BINDING = re.compile(r"binding file \S+ \[\d+\] to (\S+) \[\d+\]: \w+ symbol `(\w+)'")


def bindings(program):
    """{function: {the file names its references went to}}"""
    env = {k: v for k, v in os.environ.items() if not k.startswith("LD_")}
    env.update(LD_BIND_NOW="1", LD_DEBUG="bindings")
    r = subprocess.run([program, "--help"], env=env, capture_output=True, text=True, errors="replace", timeout=60)
    found = {name: set() for name in FUNCTIONS}
    for target, symbol in BINDING.findall(r.stderr):
        if symbol in found:
            found[symbol].add(os.path.basename(target))
    return found


def problems(found, allocator):
    """What of `found` is not the allocator's."""
    out = []
    for name, targets in sorted(found.items()):
        if not targets:
            out.append("no reference to %s was seen" % name)
        out += ["%s goes to %s" % (name, t) for t in sorted(targets) if not t.startswith(LIBRARIES[allocator])]
    return out


def main(argv):
    if len(argv) < 2 or argv[0] not in LIBRARIES:
        print(__doc__, file=sys.stderr)
        return 2
    allocator, other = argv[0], "tcmalloc" if argv[0] == "system" else "system"
    failed = 0
    for program in argv[1:]:
        found = bindings(program)
        wrong = problems(found, allocator)
        if not problems(found, other):
            wrong.append("the reading does not tell %s from %s" % (allocator, other))
        for what in wrong:
            print("FAILED: %s (allocator=%s): %s" % (os.path.basename(program), allocator, what))
        failed += bool(wrong)
        if not wrong:
            print("%s: malloc, free, calloc and realloc are those of %s" % (os.path.basename(program), ", ".join(sorted(found["malloc"]))))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
