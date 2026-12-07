# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.5, 59.4, 59.7, 59.6, 59.7, 59.6 | AC on, profile performance, governor performance x4, load 3.98/3.71/4.06 | AC on, profile performance, governor performance x4, load 4.54/3.95/4.02 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/s17-b-span/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-b-span

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 184927 | 184919 | -0.0 % | 0.997 .. 1.005 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15944 | 15971 | +0.2 % | 0.998 .. 1.009 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 1.000 .. 1.000 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 328536 | 328361 | -0.1 % | 0.992 .. 1.006 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8279 | 8318 | +0.5 % | 0.997 .. 1.011 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 372431 | 557955 | +49.8 % | 1.419 .. 1.534 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4829 | 4760 | -1.4 % | 0.971 .. 1.008 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 322798 | 322903 | +0.0 % | 0.993 .. 1.009 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 9222 | 9196 | -0.3 % | 0.992 .. 1.008 | 6 % (measured spread) | within |
