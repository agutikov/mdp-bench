# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=fixed_sleep;send_wait_pause=20us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.8, 42.8, 42.8, 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 5.28/4.36/3.87 | AC on, profile performance, governor performance x4, load 5.75/4.85/4.16 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-sleep/bench-release --rounds 6 --out runs/options/wait-sleep-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k cpu_ns_per_unit: +10.7 % (threshold 6 %)
* rr-1k messages_per_s: -8.0 % (threshold 6 %)
* rr-1k cpu_ns_per_unit: +8.6 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 775075 | 729536 | -5.9 % | 0.937 .. 0.950 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3272 | 3623 | +10.7 % | 1.100 .. 1.113 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1091302 | 1165657 | +6.8 % | 1.060 .. 1.088 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2534 | 2624 | +3.5 % | 1.023 .. 1.052 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 499336 | 459442 | -8.0 % | 0.915 .. 0.925 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6456 | 7014 | +8.6 % | 1.081 .. 1.092 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2884 | +10.0 % | 1.100 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3408 | +8.3 % | 1.083 .. 1.083 | 50 % (measured spread) | within |
