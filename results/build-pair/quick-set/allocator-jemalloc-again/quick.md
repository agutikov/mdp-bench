# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 16.5, 16.5, 16.6, 16.5, 16.5, 16.5 | AC on, profile performance, governor performance x4, load 6.11/5.69/4.92 | AC on, profile performance, governor performance x4, load 4.5/5.25/4.84 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/payload-jemalloc/bench-release --no-build --rounds 6 --only rr-16k --out runs/quick-alloc-jemalloc-again

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-16k | messages_per_s | 50232 | 51727 | +3.0 % | 1.023 .. 1.046 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 56750 | 54441 | -4.1 % | 0.949 .. 0.973 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1966 | 1966 | +0.0 % | 0.933 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2621 | 2359 | -10.0 % | 0.900 .. 1.000 | 27.6 % (measured spread) | within |
