# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=2ms

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.7, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 4.25/3.42/3.44 | AC on, profile performance, governor performance x4, load 3.15/3.16/3.33 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-2ms/bench-release --rounds 3 --out runs/options/pause-2ms-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k messages_per_s: -47.0 % (threshold 6 %)
* oneway-1k-consume messages_per_s: -57.6 % (threshold 11.2 %)
* oneway-1k-consume cpu_ns_per_unit: +7.7 % (threshold 6 %)
* rr-1k messages_per_s: -49.6 % (threshold 6 %)
* rr-1k rtt_p99_us: +120.0 % (threshold 38.2 %)
* rr-1k rtt_p999_us: +96.0 % (threshold 50 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 775162 | 410727 | -47.0 % | 0.525 .. 0.532 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3276 | 3428 | +4.6 % | 1.034 .. 1.049 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1088458 | 461883 | -57.6 % | 0.421 .. 0.424 | 11.2 % (measured spread) | worse, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2540 | 2735 | +7.7 % | 1.074 .. 1.078 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | messages_per_s | 497702 | 251004 | -49.6 % | 0.445 .. 0.588 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6483 | 6426 | -0.9 % | 0.967 .. 1.013 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 5767 | +120.0 % | 2.200 .. 2.200 | 38.2 % (measured spread) | worse, beyond 38.2 % |
| rr-1k | rtt_p999_us | 3146 | 6166 | +96.0 % | 1.782 .. 2.000 | 50 % (measured spread) | worse, beyond 50 % |
