#!/usr/bin/env bash
# Builds the mdp library and this tree for benchmarks and prints the path of mdp_peer.
# BUILDTYPE (default release) is the Meson build type of both; the directories are build/mdp-$BUILDTYPE
# (tools/mdp_build.sh) and build/bench-$BUILDTYPE. Every benchmark script takes its binaries from here
# (and the original's from `BUILDTYPE=... tools/build_original.sh`), so that
# both sides of a comparison have the same build type, and a benchmark never
# picks up whatever build/ was configured with.
# BENCH_CPP_ARGS adds compiler flags (e.g. "-g" for perf symbols; -g does not
# change the generated code) in directories of their own, suffix -g.
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
bt=${BUILDTYPE:-release}
bd="$root/build/bench-$bt"
args=()
if [ -n "${BENCH_CPP_ARGS:-}" ]; then
    bd="$bd-g"
    args=(-Dcpp_args="$BENCH_CPP_ARGS")
fi
mdp_build=$(BUILDTYPE="$bt" "$root/tools/mdp_build.sh")
[ -f "$bd/build.ninja" ] || meson setup "$bd" "$root" --buildtype="$bt" -Dmdp_build="$mdp_build" "${args[@]}" >&2
ninja -C "$bd" src/peer/mdp_peer >&2
echo "$bd/src/peer/mdp_peer"
