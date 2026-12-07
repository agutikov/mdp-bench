# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.2, 26.1, 26.2, 26, 26.1, 26.2 | AC on, profile performance, governor performance x4, load 4.5/3.87/3.77 | AC on, profile performance, governor performance x4, load 4.38/4.07/3.86 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-4

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 498142 | 494467 | -0.7 % | 0.906 .. 1.013 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4148 | 4149 | +0.0 % | 0.987 .. 1.011 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 377755 | 376492 | -0.3 % | 0.975 .. 1.011 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7857 | 7903 | +0.6 % | 0.983 .. 1.021 | 6 % (measured spread) | within |
