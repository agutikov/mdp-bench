# Quick set: A/B

A: mdp=aea5661c966d bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.8, 59.4, 59.9, 59.6, 59.9, 59.6 | AC on, profile performance, governor performance x4, load 4.68/4.21/4.12 | AC on, profile performance, governor performance x4, load 4.05/4.01/4.07 |

    run_benchmarks.sh quick build/sides/window-after/mdp-bench/build/bench-release build/sides/s17-a-dd128/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-a-dd128

## Worse beyond the threshold

* rr-1024-consume messages_per_s: -6.9 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195725 | 197911 | +1.1 % | 1.006 .. 1.018 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15145 | 15093 | -0.3 % | 0.992 .. 1.000 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7340 | -6.7 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8913 | 9387 | +5.3 % | 0.889 .. 1.125 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 333414 | 340401 | +2.1 % | 0.992 .. 1.042 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8061 | 7926 | -1.7 % | 0.977 .. 0.990 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 365732 | 378834 | +3.6 % | 0.980 .. 1.060 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4449 | 4355 | -2.1 % | 0.958 .. 1.008 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 358865 | 333979 | -6.9 % | 0.909 .. 0.961 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 7790 | 7639 | -1.9 % | 0.968 .. 1.004 | 6 % (measured spread) | within |
