# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 26.1, 26.3, 25.9, 25.9, 26.4, 26.3 | AC on, profile performance, governor performance x4, load 4.38/4.17/3.93 | AC on, profile performance, governor performance x4, load 4.13/4.1/3.94 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-consume-6

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 495494 | 499982 | +0.9 % | 0.988 .. 1.104 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4174 | 4156 | -0.4 % | 0.977 .. 1.021 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 382163 | 382210 | +0.0 % | 0.975 .. 1.013 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7796 | 7808 | +0.1 % | 0.995 .. 1.023 | 6 % (measured spread) | within |
