# Quick set: A/B

A: mdp=0ac2bcaf1bb3 bench=b015935d7625
B: mdp=0d739065e037 bench=b015935d7625

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 4 | 73.3, 68.7, 70.8, 68.6 | AC on, profile performance, governor performance x8, load 5.24/5.18/5.81 | AC on, profile performance, governor performance x8, load 14.05/10.47/7.89 |

    run_benchmarks.sh quick build/sides/rx-before/mdp-bench/build/bench-release build/sides/rx-after/mdp-bench/build/bench-release --no-build --rounds 4 --set tools/bench/quick_peers_long.toml --out runs/quick-rx-peers

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 377204 | 359654 | -4.7 % | 0.927 .. 0.972 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9991 | 9576 | -4.2 % | 0.943 .. 0.975 | 17.6 % (measured spread) | within |
