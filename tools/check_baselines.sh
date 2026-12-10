#!/usr/bin/env bash
# Fails if a baseline program (tools/bench: udp_mmsg, tcp_framed, sctp_msg, raw_mem, raw_mmsg, raw_tcp, raw_sctp) depends on the library: it may include no header of
# include/mdp but histogram.h (the estimator of the percentiles, a value type), see the public headers only, link
# nothing of libmdp, and call no function of namespace mdp but the histogram's. The baselines are what MDP is measured against.
#   check_baselines.sh [BUILD_DIR]     a build folder of this repository (default build)
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
bd=$(cd "${1:-build}" && pwd)
rc=0
fail() { echo "check_baselines: $*" >&2; rc=1; }

# 1. includes
bad=$(grep -rnE '#[[:space:]]*include[[:space:]]*[<"]mdp/' tools/bench --include='*.cc' --include='*.h' | grep -v 'mdp/histogram.h' || true)
[ -z "$bad" ] || fail "includes a library header other than mdp/histogram.h:"$'\n'"$bad"
bad=$(grep -rnE '#[[:space:]]*include[[:space:]]*"(\.\./)*(src/mdp|include/mdp)' tools/bench || true)
[ -z "$bad" ] || fail "includes the library's own sources:"$'\n'"$bad"

# 2. the namespace: mdp:: appears only as mdp::histogram
bad=$(grep -rnoE 'mdp::[A-Za-z_]+' tools/bench --include='*.cc' --include='*.h' | grep -vE 'mdp::histogram$' || true)
[ -z "$bad" ] || fail "uses the library's namespace beyond histogram:"$'\n'"$bad"

# 3. the build: the public headers only, and the link line names no libmdp
[ -f "$bd/build.ninja" ] || { echo "check_baselines: $bd/build.ninja missing (build first)" >&2; exit 2; }
mdp_build=$(tools/mdp_tree.py build "$bd")
for exe in udp_mmsg tcp_framed sctp_msg raw_mem raw_mmsg raw_tcp raw_sctp; do
    cmds=$(ninja -C "$bd" -t commands "tools/bench/$exe")
    if grep -qE 'libmdp(\.so|\.a)|-lmdp( |$)|src/mdp/' <<<"$cmds"; then
        fail "$exe links or compiles against the library"
    fi
    for d in $(grep -oE '(^| )-I[^ ]+' <<<"$cmds" | sed -E 's/^ ?-I//' | sort -u); do
        case "$d" in /*) ;; *) d=$(cd "$bd" && realpath -m "$d") ;; esac
        case "$d" in
            "$mdp_build/include"|"$bd/tools/bench"*|"$root/tools/bench"*|"$bd/src/peer"*|"$root/src/peer"*) ;;
            *) fail "$exe is compiled with -I$d" ;;
        esac
    done
    if [ -f "$bd/tools/bench/$exe" ] && ldd "$bd/tools/bench/$exe" | grep -q libmdp; then
        fail "$exe is linked with libmdp"
    fi
done
[ $rc -eq 0 ] && echo "check_baselines: ok"
exit $rc
