# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=payload_pool_bytes=268435456

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 25.9, 25.9, 25.9, 25.9, 25.9, 25.9 | AC on, profile performance, governor performance x4, load 2.79/3.63/3.79 | AC on, profile performance, governor performance x4, load 4.01/3.88/3.86 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/on-ring-pool/bench-release --rounds 6 --out runs/options/on-ring-pool --no-build --only rr-1024-consume,oneway-4k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 1053076 | 1118514 | +6.2 % | 1.039 .. 1.077 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2618 | 2494 | -4.7 % | 0.935 .. 0.963 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 541565 | 575269 | +6.2 % | 1.051 .. 1.075 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6000 | 5682 | -5.3 % | 0.942 .. 0.959 | 8.5 % (measured spread) | within |
