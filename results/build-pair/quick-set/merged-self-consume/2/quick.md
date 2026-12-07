# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.2, 26.4, 26.3, 26.1, 26.4, 26.1 | AC on, profile performance, governor performance x4, load 3.92/3.65/3.72 | AC on, profile performance, governor performance x4, load 3.24/3.49/3.66 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-2

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 500281 | 498456 | -0.4 % | 0.920 .. 1.004 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4148 | 4162 | +0.3 % | 0.997 .. 1.016 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 381159 | 381635 | +0.1 % | 0.987 .. 1.022 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7806 | 7811 | +0.1 % | 0.979 .. 1.016 | 6 % (measured spread) | within |
