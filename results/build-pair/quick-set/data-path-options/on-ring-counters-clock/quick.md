# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=peer_traffic_counters=false;receive_clock=call

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 25.9, 25.9, 25.9, 25.9, 25.9, 25.9 | AC on, profile performance, governor performance x4, load 3.81/3.67/3.72 | AC on, profile performance, governor performance x4, load 3.38/3.54/3.66 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/on-ring-counters-clock/bench-release --rounds 6 --out runs/options/on-ring-counters-clock --no-build --only rr-1024-consume,oneway-4k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 1066693 | 1112619 | +4.3 % | 1.030 .. 1.062 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2606 | 2464 | -5.4 % | 0.940 .. 0.950 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 545961 | 572591 | +4.9 % | 1.030 .. 1.063 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 5956 | 5628 | -5.5 % | 0.932 .. 0.958 | 8.5 % (measured spread) | within |
