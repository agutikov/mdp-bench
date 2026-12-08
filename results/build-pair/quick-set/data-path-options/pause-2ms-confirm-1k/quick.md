# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=2ms

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.8, 42.7, 42.8, 42.7, 42.7, 42.8 | AC on, profile performance, governor performance x4, load 2.02/3.28/3.7 | AC on, profile performance, governor performance x4, load 2.58/2.84/3.42 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-2ms/bench-release --rounds 6 --out runs/options/pause-2ms-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k messages_per_s: -47.2 % (threshold 6 %)
* oneway-1k-consume messages_per_s: -57.6 % (threshold 11.2 %)
* oneway-1k-consume cpu_ns_per_unit: +7.3 % (threshold 6 %)
* rr-1k messages_per_s: -48.4 % (threshold 6 %)
* rr-1k rtt_p99_us: +120.0 % (threshold 38.2 %)
* rr-1k rtt_p999_us: +95.1 % (threshold 50 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 772708 | 408060 | -47.2 % | 0.524 .. 0.532 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3287 | 3427 | +4.3 % | 1.040 .. 1.053 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1085796 | 460894 | -57.6 % | 0.422 .. 0.432 | 11.2 % (measured spread) | worse, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2551 | 2736 | +7.3 % | 1.042 .. 1.097 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | messages_per_s | 499860 | 258057 | -48.4 % | 0.480 .. 0.535 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6452 | 6357 | -1.5 % | 0.980 .. 0.998 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 5767 | +120.0 % | 2.000 .. 2.200 | 38.2 % (measured spread) | worse, beyond 38.2 % |
| rr-1k | rtt_p999_us | 3146 | 6138 | +95.1 % | 1.920 .. 1.980 | 50 % (measured spread) | worse, beyond 50 % |
