# Quick set: A/B

A: mdp=f28d358c7fb8 bench=64f04356213b
B: mdp=79ab59a56463 bench=dd9c3c8f8bcf

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.2, 26.2, 26.1, 26.2, 26.2, 26.2 | AC on, profile performance, governor performance x4, load 4.7/4.53/4.94 | AC on, profile performance, governor performance x4, load 3.78/4.19/4.74 |

    run_benchmarks.sh quick build/sides/before-layout3/mdp-bench/build/bench-release build/sides/after/mdp-bench/build/bench-release --no-build --rounds 6 --only oneway-4k-consume,rr-1024-consume --out runs/quick-batch-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 1280047 | 1590388 | +24.2 % | 0.976 .. 1.294 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2128 | 1887 | -11.3 % | 0.867 .. 0.970 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 701926 | 775061 | +10.4 % | 1.074 .. 1.147 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 4395 | 3993 | -9.2 % | 0.877 .. 0.931 | 8.5 % (measured spread) | better, beyond 8.5 % |
