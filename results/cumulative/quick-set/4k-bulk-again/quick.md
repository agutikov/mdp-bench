# Quick set: A/B

A: mdp=3c08667c8b4c bench=6651d6776ab3
B: mdp=7467788882a2 bench=8ebc148ce3a4

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 15, 14.9, 14.9, 14.9, 15.1, 15 | AC on, profile performance, governor performance x4, load 0.42/2.26/3.08 | AC on, profile performance, governor performance x4, load 1.56/2.17/2.98 |

    run_benchmarks.sh quick <repo>/build/sides/unoptimized-peer/mdp-bench/build/bench-release <repo>/build/sides/optimized/mdp-bench/build/bench-release --rounds 6 --no-build --only bulk-1m --out <repo>/runs/headline-bulk-again

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bulk-1m | payload_gbytes_per_s | 1.812 | 1.83 | +1.0 % | 1.007 .. 1.013 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1685738 | 1546906 | -8.2 % | 0.917 .. 0.918 | 5 % (measured spread) | better, beyond 5 % |
