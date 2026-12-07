# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 60.8, 60.9, 47.9, 61.2, 48.4, 49.3 | AC on, profile performance, governor performance x8, load 5.64/5.08/4.45 | AC on, profile performance, governor performance x8, load 6.11/5.69/4.92 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/payload-mimalloc/bench-release --no-build --rounds 6 --only mixed,peers-16 --out runs/quick-alloc-mimalloc-again

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 325377 | 369981 | +13.7 % | 1.152 .. 1.383 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 12245 | 11662 | -4.8 % | 0.879 .. 0.969 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 56261 | 62349 | +10.8 % | 0.979 .. 1.220 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 27892 | 25638 | -8.1 % | 0.846 .. 1.030 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 32506 | -3.1 % | 0.117 .. 8.533 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 3 | excluded: verdict_failed: bounded_memory |
| peers-16 | b | 5 | excluded: verdict_failed: bounded_memory |
| peers-16 | b | 6 | excluded: verdict_failed: bounded_memory |
