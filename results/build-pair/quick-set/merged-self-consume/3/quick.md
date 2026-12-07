# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.2, 26.2, 26.3, 26.1, 26.4, 26 | AC on, profile performance, governor performance x4, load 3.24/3.49/3.66 | AC on, profile performance, governor performance x4, load 4.5/3.87/3.77 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-3

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 499607 | 501513 | +0.4 % | 0.992 .. 1.102 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4142 | 4156 | +0.3 % | 0.993 .. 1.011 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 379674 | 380711 | +0.3 % | 0.960 .. 1.013 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7843 | 7788 | -0.7 % | 0.986 .. 1.025 | 6 % (measured spread) | within |
