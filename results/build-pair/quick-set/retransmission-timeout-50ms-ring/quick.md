# Quick set: A/B

A: mdp=aea5661c966d bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.5, 59.6, 59.7, 59.6, 59.7, 59.6 | AC on, profile performance, governor performance x4, load 3.81/3.87/3.96 | AC on, profile performance, governor performance x4, load 4.32/3.95/3.94 |

    run_benchmarks.sh quick build/sides/window-after/mdp-bench/build/bench-release build/sides/s17-a-rto50/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-a-rto50

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 196176 | 195310 | -0.4 % | 0.990 .. 1.001 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15121 | 15159 | +0.3 % | 1.001 .. 1.009 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.000 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 333749 | 343336 | +2.9 % | 1.010 .. 1.045 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8059 | 7958 | -1.3 % | 0.979 .. 0.994 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 365112 | 485627 | +33.0 % | 1.307 .. 1.358 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4454 | 4183 | -6.1 % | 0.916 .. 0.963 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | messages_per_s | 358021 | 380869 | +6.4 % | 1.042 .. 1.072 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 7766 | 7829 | +0.8 % | 1.001 .. 1.012 | 6 % (measured spread) | within |
