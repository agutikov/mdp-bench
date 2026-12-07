# Quick set: A/B

A: mdp=aea5661c966d bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 60, 59.8, 60, 59.8, 60.1, 59.8 | AC on, profile performance, governor performance x4, load 4.28/4.1/4.04 | AC on, profile performance, governor performance x4, load 3.81/3.87/3.96 |

    run_benchmarks.sh quick build/sides/window-after/mdp-bench/build/bench-release build/sides/s17-a-span1m/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-a-span1m

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195336 | 195497 | +0.1 % | 0.994 .. 1.004 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15152 | 15158 | +0.0 % | 0.997 .. 1.007 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.016 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 333570 | 342029 | +2.5 % | 1.000 .. 1.054 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8091 | 8009 | -1.0 % | 0.985 .. 0.994 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 363620 | 481068 | +32.3 % | 1.250 .. 1.363 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4460 | 4172 | -6.4 % | 0.902 .. 0.952 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | messages_per_s | 358782 | 382306 | +6.6 % | 1.043 .. 1.096 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 7764 | 7771 | +0.1 % | 0.992 .. 1.004 | 6 % (measured spread) | within |
