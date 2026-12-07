# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.1, 26.1, 26.1, 25.8, 26.3, 25.9 | AC on, profile performance, governor performance x4, load 4.38/4.07/3.86 | AC on, profile performance, governor performance x4, load 4.38/4.17/3.93 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-5

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 496758 | 499440 | +0.5 % | 0.981 .. 1.207 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4176 | 4173 | -0.1 % | 0.985 .. 1.007 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 380044 | 378998 | -0.3 % | 0.971 .. 1.016 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7874 | 7855 | -0.2 % | 0.984 .. 1.025 | 6 % (measured spread) | within |
