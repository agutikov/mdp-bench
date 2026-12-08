# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=50us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.8, 42.8, 42.8, 42.8, 42.8, 42.9 | AC on, profile performance, governor performance x4, load 5.75/4.85/4.16 | AC on, profile performance, governor performance x4, load 4.06/4.18/4.02 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-50us/bench-release --rounds 6 --out runs/options/pause-50us-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k cpu_ns_per_unit: +9.5 % (threshold 6 %)
* rr-1k messages_per_s: -6.5 % (threshold 6 %)
* rr-1k cpu_ns_per_unit: +7.0 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 772876 | 746107 | -3.5 % | 0.955 .. 0.979 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3275 | 3587 | +9.5 % | 1.086 .. 1.103 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1088975 | 1136033 | +4.3 % | 1.033 .. 1.054 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2537 | 2574 | +1.5 % | 1.010 .. 1.018 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 499606 | 466974 | -6.5 % | 0.931 .. 0.939 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6435 | 6885 | +7.0 % | 1.067 .. 1.071 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2884 | +10.0 % | 1.100 .. 1.200 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3408 | +8.3 % | 1.000 .. 1.167 | 50 % (measured spread) | within |
