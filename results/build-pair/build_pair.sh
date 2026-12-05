#!/usr/bin/env bash
# build_pair.sh REF_COMMIT NEW_COMMIT: two clean clones of mdp, each at one commit, each built for benchmarks (release) with
# this tree's mdp_peer and the test peer of the invariance harness beside it. A commit of mdp that carries its own
# tools/bench_build.sh is built with that. The clones go to build/build-pair/ref and build/build-pair/new (git-ignored); a
# clone names its build: the runner's --repo reads the commit and the dirty flag there.
# One line per build: NAME COMMIT BUILD_DIR.
set -euo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
[ $# -eq 2 ] || { echo "usage: $0 REF_COMMIT NEW_COMMIT" >&2; exit 2; }
src=$("$root/tools/mdp_tree.py" source)
for pair in "ref $1" "new $2"; do
    read -r name commit <<<"$pair"
    full=$(git -C "$src" rev-parse --verify "$commit^{commit}")
    dir="$root/build/build-pair/$name"
    [ -d "$dir/.git" ] || git clone -q --no-checkout "$src" "$dir"
    git -C "$dir" fetch -q "$src" "$full"
    git -C "$dir" checkout -q --detach "$full"
    if [ -x "$dir/tools/bench_build.sh" ]; then
        bench="$dir/build/bench-release"
        "$dir/tools/bench_build.sh" >/dev/null
    else
        lib="$root/build/build-pair/$name-mdp"
        bench="$root/build/build-pair/$name-bench"
        [ -f "$lib/build.ninja" ] || meson setup "$lib" "$dir" --buildtype=release -Dtests=false -Dexamples=false >&2
        ninja -C "$lib" >&2
        [ -f "$bench/build.ninja" ] || meson setup "$bench" "$root" --buildtype=release -Dmdp_build="$lib" >&2
        ninja -C "$bench" src/peer/mdp_peer >&2
    fi
    ninja -C "$bench" tests/helper_peer >&2
    [ -z "$(git -C "$dir" status --porcelain --untracked-files=no)" ] || { echo "$dir: tracked files differ" >&2; exit 1; }
    echo "$name $full $bench"
done
