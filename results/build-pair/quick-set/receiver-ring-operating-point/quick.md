# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.3, 59.4, 59.4, 59.9, 59.6, 59.7 | AC on, profile performance, governor performance x4, load 0.71/4.12/4.82 | AC on, profile performance, governor performance x4, load 4.18/4.17/4.65 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/window-after/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-op

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 184921 | 196365 | +6.2 % | 1.055 .. 1.067 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15943 | 15132 | -5.1 % | 0.947 .. 0.951 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.027 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 327851 | 333588 | +1.7 % | 1.003 .. 1.031 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8329 | 8073 | -3.1 % | 0.965 .. 0.983 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 373223 | 364581 | -2.3 % | 0.936 .. 0.999 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4822 | 4560 | -5.4 % | 0.925 .. 0.951 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 321632 | 359651 | +11.8 % | 1.091 .. 1.152 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 9222 | 7786 | -15.6 % | 0.840 .. 0.850 | 6 % (measured spread) | better, beyond 6 % |
