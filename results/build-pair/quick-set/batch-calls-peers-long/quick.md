# Quick set: A/B

A: mdp=f28d358c7fb8 bench=64f04356213b
B: mdp=79ab59a56463 bench=dd9c3c8f8bcf

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 4 | 70.6, 69.8, 70.8, 68.5 | AC on, profile performance, governor performance x8, load 3.78/4.19/4.74 | AC on, profile performance, governor performance x8, load 16.11/11.36/7.58 |

    run_benchmarks.sh quick build/sides/before-layout3/mdp-bench/build/bench-release build/sides/after/mdp-bench/build/bench-release --no-build --rounds 4 --set tools/bench/quick_peers_long.toml --out runs/quick-batch-peers

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 373808 | 376223 | +0.6 % | 0.985 .. 1.012 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9361 | 9199 | -1.7 % | 0.982 .. 0.995 | 17.6 % (measured spread) | within |
