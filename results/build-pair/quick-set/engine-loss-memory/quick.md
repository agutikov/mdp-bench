# Quick set: A/B

A: mdp=d069d0143186 bench=5e581b6c354c
B: mdp=96fa5f022583 bench=ff3c1fde5e30

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 17.3, 17.1, 17.3, 17.3, 17.1, 17 | AC on, profile performance, governor performance x4, load 4.17/4.03/3.8 | AC on, profile performance, governor performance x4, load 2.95/3.69/3.71 |

    run_benchmarks.sh quick build/sides/engine-before/mdp-bench/build/bench-release build/sides/engine-after/mdp-bench/build/bench-release --no-build --rounds 6 --only loss-1 --out runs/quick-engine-loss-memory

## Worse beyond the threshold

* loss-1 cpu_ns_per_unit: +53.1 % (threshold 23.1 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| loss-1 | messages_per_s | 115756 | 119434 | +3.2 % | 0.985 .. 1.036 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 15069 | 23071 | +53.1 % | 1.526 .. 1.543 | 23.1 % (measured spread) | worse, beyond 23.1 % |
| loss-1 | rtt_p99_us | 1311 | 1180 | -10.0 % | 0.900 .. 0.900 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 1704 | 1704 | +0.0 % | 0.923 .. 1.000 | 12.5 % (measured spread) | within |
