#!/usr/bin/env bash
# Builds the mdp library (the tree tools/mdp_tree.py names; no tests, no examples) in build/mdp-$BUILDTYPE (default release) and
# prints the directory. BENCH_CPP_ARGS adds compiler flags (e.g. "-g" for perf symbols) in its own directory, suffix -g.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
src=$("$root/tools/mdp_tree.py" source)
bt=${BUILDTYPE:-release}
bd="$root/build/mdp-$bt"
args=()
if [ -n "${BENCH_CPP_ARGS:-}" ]; then
    bd="$bd-g"
    args=(-Dcpp_args="$BENCH_CPP_ARGS")
fi
[ -f "$bd/build.ninja" ] || meson setup "$bd" "$src" --buildtype="$bt" -Dtests=false -Dexamples=false "${args[@]}" >&2
ninja -C "$bd" >&2
echo "$bd"
