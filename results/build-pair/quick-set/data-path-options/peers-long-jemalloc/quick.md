# Quick set: A/B

A: mdp=ac86b82c7210 bench=9fe28770a939
B: mdp=ac86b82c7210 bench=9fe28770a939 mdp_options=allocator=jemalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 79.1, 91.4, 81.9, 82.1, 83.7, 80.4 | AC on, profile performance, governor performance x8, load 3.17/3.52/3.6 | AC on, profile performance, governor performance x8, load 7.21/6.82/5.27 |

    run_benchmarks.sh quick build/sides/closing/mdp-bench/build/bench-release build/sides/closing-jemalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/peers-long-jemalloc --no-build --set tools/bench/quick_peers_long.toml

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 392022 | 399070 | +1.8 % | 0.989 .. 1.065 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9398 | 9306 | -1.0 % | 0.971 .. 1.009 | 17.6 % (measured spread) | within |
