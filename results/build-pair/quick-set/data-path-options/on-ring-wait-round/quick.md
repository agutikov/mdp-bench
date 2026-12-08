# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=send_wait=gather_after_round

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 25.9, 25.8, 25.9, 25.9, 25.9, 25.9 | AC on, profile performance, governor performance x4, load 3.13/3.55/3.74 | AC on, profile performance, governor performance x4, load 3.45/3.52/3.7 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/on-ring-wait-round/bench-release --rounds 6 --out runs/options/on-ring-wait-round --no-build --only rr-1024-consume,oneway-4k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 1055353 | 1029658 | -2.4 % | 0.950 .. 0.987 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2638 | 2647 | +0.4 % | 0.995 .. 1.020 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 546625 | 543294 | -0.6 % | 0.979 .. 1.016 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 5963 | 5979 | +0.3 % | 0.988 .. 1.016 | 8.5 % (measured spread) | within |
