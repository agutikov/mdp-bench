# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.4, 59.7, 59.6, 59.7, 59.4, 59.5 | AC on, profile performance, governor performance x4, load 4.1/4.09/4.08 | AC on, profile performance, governor performance x4, load 4.68/4.21/4.12 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/s17-b-hb20/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-b-hb20

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 184030 | 184906 | +0.5 % | 0.992 .. 1.013 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15971 | 15968 | -0.0 % | 0.994 .. 1.006 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 8389 | 7864 | -6.3 % | 0.937 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.900 .. 1.125 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 329275 | 330607 | +0.4 % | 0.992 .. 1.014 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8307 | 8283 | -0.3 % | 0.988 .. 1.009 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 375359 | 365454 | -2.6 % | 0.951 .. 0.980 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4808 | 5057 | +5.2 % | 1.039 .. 1.071 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 321703 | 318141 | -1.1 % | 0.975 .. 1.007 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 9268 | 9312 | +0.5 % | 0.996 .. 1.018 | 6 % (measured spread) | within |
