# Quick set: A/B

A: mdp=0ac2bcaf1bb3 bench=b015935d7625
B: mdp=0d739065e037 bench=b015935d7625

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 12 | 17.1, 17.3, 17.1, 17.2, 17.3, 17.1, 17.1, 17.5, 17, 17.1, 17.2, 17.1 | AC on, profile performance, governor performance x4, load 4.04/5.24/4.31 | AC on, profile performance, governor performance x4, load 4.71/5.01/4.41 |

    run_benchmarks.sh quick build/sides/rx-before/mdp-bench/build/bench-release build/sides/rx-after/mdp-bench/build/bench-release --no-build --rounds 12 --only loss-1 --out runs/quick-rx-loss

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| loss-1 | messages_per_s | 118468 | 119435 | +0.8 % | 0.984 .. 1.023 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 23320 | 22150 | -5.0 % | 0.922 .. 1.001 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 1311 | 1180 | -10.0 % | 0.900 .. 1.111 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 1966 | 1835 | -6.7 % | 0.650 .. 1.538 | 12.5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| loss-1 | b | 5 | excluded: verdict_failed: bounded_memory |
| loss-1 | a | 8 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| loss-1 | b | 10 | excluded: noisy_neighbour: other work used 22% of the run's CPUs before the start (limit 20%) |
