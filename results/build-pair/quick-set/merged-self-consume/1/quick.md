# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26, 26.1, 25.9, 26.3, 26, 26 | AC on, profile performance, governor performance x4, load 3.49/3.58/3.72 | AC on, profile performance, governor performance x4, load 3.92/3.65/3.72 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-1

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 501255 | 484641 | -3.3 % | 0.917 .. 1.007 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4147 | 4166 | +0.5 % | 0.985 .. 1.044 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 379501 | 380885 | +0.4 % | 0.995 .. 1.014 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7884 | 7821 | -0.8 % | 0.990 .. 1.005 | 6 % (measured spread) | within |
