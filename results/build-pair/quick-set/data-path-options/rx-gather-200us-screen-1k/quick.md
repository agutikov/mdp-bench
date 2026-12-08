# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=200us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43, 43, 43 | AC on, profile performance, governor performance x4, load 4.12/3.81/3.72 | AC on, profile performance, governor performance x4, load 3.51/3.57/3.64 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-200us/bench-release --rounds 3 --out runs/options/rx-gather-200us-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k-consume messages_per_s: -23.9 % (threshold 11.2 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 770173 | 827863 | +7.5 % | 1.068 .. 1.079 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3283 | 3036 | -7.5 % | 0.922 .. 0.926 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1086003 | 826835 | -23.9 % | 0.759 .. 0.764 | 11.2 % (measured spread) | worse, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2555 | 2518 | -1.4 % | 0.979 .. 0.989 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 498380 | 471541 | -5.4 % | 0.946 .. 0.949 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6468 | 6433 | -0.5 % | 0.993 .. 1.000 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3146 | -7.7 % | 0.923 .. 1.000 | 50 % (measured spread) | within |
