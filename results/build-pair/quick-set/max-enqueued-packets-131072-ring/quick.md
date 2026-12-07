# Quick set: A/B

A: mdp=aea5661c966d bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.6, 59.7, 59.8, 59.7, 59.7, 59.5 | AC on, profile performance, governor performance x4, load 3.74/3.84/3.98 | AC on, profile performance, governor performance x4, load 4.28/4.1/4.04 |

    run_benchmarks.sh quick build/sides/window-after/mdp-bench/build/bench-release build/sides/s17-a-span131/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-a-span131

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 196031 | 195793 | -0.1 % | 0.992 .. 1.001 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15141 | 15149 | +0.1 % | 0.996 .. 1.008 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7602 | 7602 | +0.0 % | 0.933 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.125 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 333514 | 342713 | +2.8 % | 1.000 .. 1.050 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8100 | 7977 | -1.5 % | 0.978 .. 0.991 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 367936 | 481841 | +31.0 % | 1.187 .. 1.343 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4448 | 4242 | -4.6 % | 0.932 .. 0.974 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 361068 | 381875 | +5.8 % | 1.010 .. 1.081 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7782 | 7779 | -0.0 % | 0.990 .. 1.004 | 6 % (measured spread) | within |
