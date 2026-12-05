#!/usr/bin/env bash
# Builds the preserved original implementation (git tag mdp-original of mdp, a
# tree that holds its own mdp_peer) in a worktree of the mdp checkout under
# build/original and prints the path of its mdp_peer.
# BUILDTYPE (Meson build type) selects the build directory: unset keeps the
# tag's default build (debug) in build/original/build;
# a value builds in build/original/build-$BUILDTYPE (benchmarks use release,
# see tools/bench_build.sh). BENCH_CPP_ARGS as in tools/bench_build.sh (directory
# suffix -g).
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
src=$("$root/tools/mdp_tree.py" source)
wt="$root/build/original"
if [ ! -e "$wt/.git" ]; then
    git -C "$src" worktree prune >&2
    git -C "$src" worktree add --detach "$wt" mdp-original >&2
fi
if [ -n "${BUILDTYPE:-}" ]; then
    bd="$wt/build-$BUILDTYPE"
    args=(--buildtype="$BUILDTYPE")
    if [ -n "${BENCH_CPP_ARGS:-}" ]; then
        bd="$bd-g"
        args+=(-Dcpp_args="$BENCH_CPP_ARGS")
    fi
    [ -f "$bd/build.ninja" ] || meson setup "$bd" "$wt" "${args[@]}" >&2
else
    bd="$wt/build"
    [ -f "$bd/build.ninja" ] || meson setup "$bd" "$wt" >&2
fi
ninja -C "$bd" >&2
echo "$bd/src/peer/mdp_peer"
