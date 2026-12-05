#!/usr/bin/env bash
# Runs every command of tools/generators.list with --check: each generated file is what its inputs give.
set -euo pipefail
cd "$(dirname "$0")/.."
rc=0
while read -r g; do
    case "$g" in ''|'#'*) continue ;; esac
    echo "$g --check"
    $g --check || rc=1
done < tools/generators.list
exit $rc
