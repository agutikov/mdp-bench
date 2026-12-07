# Quick set: A/B

A: mdp=04382f4fd489 bench=8e4f9d8ed32d
B: mdp=e05920a06da3 bench=8e4f9d8ed32d

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 12 | 30.8, 31.2, 31.1, 31.8, 31, 30.9, 31.2, 31.2, 31.3, 43.3, 31.2, 43.6 | AC on, profile performance, governor performance x8, load 2.97/3.31/3.65 | AC on, profile performance, governor performance x8, load 5.39/4.6/4.11 |

    run_benchmarks.sh quick build/sides/s18-gso-final/mdp-bench/build/bench-release build/sides/s18-gro/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/s18-gro-peers --only peers-16 --rounds 12

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 360709 | 355870 | -1.3 % | 0.873 .. 1.068 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10347 | 10315 | -0.3 % | 0.967 .. 1.030 | 17.6 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 10 | excluded: verdict_failed: bounded_memory |
