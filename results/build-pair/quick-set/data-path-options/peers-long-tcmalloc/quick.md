# Quick set: A/B

A: mdp=ac86b82c7210 bench=9fe28770a939
B: mdp=ac86b82c7210 bench=9fe28770a939 mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 97.9, 83.9, 92.3, 82.5, 84.4, 87.3 | AC on, profile performance, governor performance x8, load 7.21/6.82/5.27 | AC on, profile performance, governor performance x8, load 4.85/6.34/5.77 |

    run_benchmarks.sh quick build/sides/closing/mdp-bench/build/bench-release build/sides/closing-tcmalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/peers-long-tcmalloc --no-build --set tools/bench/quick_peers_long.toml

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 386802 | 410532 | +6.1 % | 1.031 .. 1.127 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9479 | 8852 | -6.6 % | 0.914 .. 0.963 | 17.6 % (measured spread) | within |
