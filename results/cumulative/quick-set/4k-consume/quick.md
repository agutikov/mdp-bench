# Quick set: A/B

A: mdp=3c08667c8b4c bench=c9866f0106a2
B: mdp=7467788882a2 bench=8ebc148ce3a4

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.8, 26.7, 26.6, 26.7, 26.7, 26.8 | AC on, profile performance, governor performance x4, load 4.66/4.34/6.58 | AC on, profile performance, governor performance x4, load 4.22/4.27/6.19 |

    run_benchmarks.sh quick <repo>/build/sides/consume-unoptimized/mdp-bench/build/bench-release <repo>/build/sides/optimized/mdp-bench/build/bench-release --rounds 6 --no-build --only oneway-4k-consume,rr-1024-consume --out <repo>/runs/headline-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 325399 | 1236974 | +280.1 % | 3.498 .. 4.007 | 45.4 % (measured spread) | better, beyond 45.4 % |
| oneway-4k-consume | cpu_ns_per_unit | 5892 | 2231 | -62.1 % | 0.367 .. 0.406 | 11.7 % (measured spread) | better, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 207042 | 730338 | +252.7 % | 3.364 .. 3.731 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 12629 | 4242 | -66.4 % | 0.321 .. 0.353 | 8.5 % (measured spread) | better, beyond 8.5 % |
