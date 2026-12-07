# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.1, 26.2, 26, 26.4, 25.8, 26 | AC on, profile performance, governor performance x4, load 3.58/3.91/3.92 | AC on, profile performance, governor performance x4, load 3.75/3.92/3.93 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-9

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 486676 | 501401 | +3.0 % | 1.008 .. 1.115 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4150 | 4180 | +0.7 % | 0.975 .. 1.015 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 378779 | 380353 | +0.4 % | 0.991 .. 1.013 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7840 | 7822 | -0.2 % | 0.994 .. 1.012 | 6 % (measured spread) | within |
