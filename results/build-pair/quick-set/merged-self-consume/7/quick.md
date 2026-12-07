# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.1, 26.3, 26.1, 26.2, 25.9, 26 | AC on, profile performance, governor performance x4, load 4.13/4.1/3.94 | AC on, profile performance, governor performance x4, load 4.29/4.16/3.99 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-7

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 502774 | 495159 | -1.5 % | 0.914 .. 1.000 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4167 | 4157 | -0.2 % | 0.994 .. 1.010 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 379924 | 382491 | +0.7 % | 0.983 .. 1.032 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7828 | 7808 | -0.3 % | 0.979 .. 1.020 | 6 % (measured spread) | within |
