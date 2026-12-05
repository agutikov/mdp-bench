#!/usr/bin/env bash
# Builds the counting `operator new` (tests/collect/count_allocs_preload.cc) that the profile jobs preload to count allocations, and prints the path of the library.
# The directory is build/alloc, configured here with -Dcount_allocs=true when it does not exist (the same way tools/bench_build.sh sets up its directories);
# ALLOC_BUILD_DIR names another directory (a test builds one in a scratch folder). BUILDTYPE (default release) is the Meson build type. The counter links
# nothing of mdp: the mdp build that MDP_BUILD names serves to configure the directory when it is a plain one (no sanitizer: the counter is a release
# library to preload), otherwise one is made (tools/mdp_build.sh).
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
bd=${ALLOC_BUILD_DIR:-$root/build/alloc}
bt=${BUILDTYPE:-release}
if [ ! -f "$bd/build.ninja" ]; then
    mdp_build=${MDP_BUILD:-}
    if [ -n "$mdp_build" ] && [ "$("$root/tools/mdp_tree.py" describe "$mdp_build" | sed -n 3p)" != none ]; then
        mdp_build=
    fi
    [ -n "$mdp_build" ] || mdp_build=$(BUILDTYPE="$bt" "$root/tools/mdp_build.sh")
    meson setup "$bd" "$root" --buildtype="$bt" -Dcount_allocs=true -Dmdp_build="$mdp_build" >&2
fi
ninja -C "$bd" tests/libmdp_count_allocs.so >&2
echo "$bd/tests/libmdp_count_allocs.so"
