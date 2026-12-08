# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=50us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 3.51/3.55/3.62 | AC on, profile performance, governor performance x4, load 3.64/3.56/3.62 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-50us/bench-release --rounds 3 --out runs/options/pause-50us-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k cpu_ns_per_unit: +9.0 % (threshold 6 %)
* rr-1k messages_per_s: -6.2 % (threshold 6 %)
* rr-1k cpu_ns_per_unit: +6.4 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 772943 | 749626 | -3.0 % | 0.958 .. 0.977 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3283 | 3578 | +9.0 % | 1.087 .. 1.098 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1092023 | 1140101 | +4.4 % | 1.040 .. 1.058 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2538 | 2574 | +1.4 % | 1.007 .. 1.023 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 499122 | 468134 | -6.2 % | 0.936 .. 0.939 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6461 | 6873 | +6.4 % | 1.064 .. 1.065 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 3146 | +20.0 % | 1.100 .. 1.200 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3408 | +8.3 % | 1.083 .. 1.167 | 50 % (measured spread) | within |
