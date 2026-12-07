# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.3, 26.5, 26.4, 26.4, 26.1, 26.3 | AC on, profile performance, governor performance x4, load 4.29/4.16/3.99 | AC on, profile performance, governor performance x4, load 3.58/3.91/3.92 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-8

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 498588 | 496011 | -0.5 % | 0.978 .. 1.099 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4163 | 4156 | -0.2 % | 0.985 .. 1.018 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 381724 | 378230 | -0.9 % | 0.975 .. 1.030 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7841 | 7866 | +0.3 % | 0.981 .. 1.023 | 6 % (measured spread) | within |
