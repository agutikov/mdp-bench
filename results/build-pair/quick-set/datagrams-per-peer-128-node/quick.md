# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.6, 59.6, 59.6, 59.7, 59.5, 59.5 | AC on, profile performance, governor performance x4, load 4.05/4.01/4.07 | AC on, profile performance, governor performance x4, load 4.07/3.91/4 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/s17-b-dd128/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-b-dd128

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 183889 | 185889 | +1.1 % | 1.007 .. 1.022 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15989 | 15862 | -0.8 % | 0.988 .. 1.003 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.937 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.908 .. 1.111 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 329033 | 335414 | +1.9 % | 1.015 .. 1.027 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8286 | 8144 | -1.7 % | 0.975 .. 0.985 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 376370 | 421522 | +12.0 % | 1.033 .. 1.255 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4829 | 4611 | -4.5 % | 0.941 .. 0.972 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 322590 | 313648 | -2.8 % | 0.887 .. 1.003 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 9221 | 8936 | -3.1 % | 0.946 .. 0.975 | 6 % (measured spread) | within |
