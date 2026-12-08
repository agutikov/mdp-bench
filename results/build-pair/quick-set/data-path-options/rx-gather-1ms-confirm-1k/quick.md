# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=1000us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43, 42.9, 42.9, 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 2.29/2.89/3.4 | AC on, profile performance, governor performance x4, load 3.03/2.9/3.27 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-1ms/bench-release --rounds 6 --out runs/options/rx-gather-1ms-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k messages_per_s: -24.0 % (threshold 6 %)
* oneway-1k-consume messages_per_s: -49.5 % (threshold 11.2 %)
* rr-1k messages_per_s: -36.9 % (threshold 6 %)
* rr-1k rtt_p99_us: +80.0 % (threshold 38.2 %)
* rr-1k rtt_p999_us: +58.3 % (threshold 50 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 772093 | 587081 | -24.0 % | 0.756 .. 0.764 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3282 | 3019 | -8.0 % | 0.919 .. 0.922 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1076633 | 543286 | -49.5 % | 0.499 .. 0.507 | 11.2 % (measured spread) | worse, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2573 | 2672 | +3.9 % | 1.029 .. 1.043 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 498223 | 314158 | -36.9 % | 0.629 .. 0.634 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6475 | 6668 | +3.0 % | 1.026 .. 1.040 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 4719 | +80.0 % | 1.636 .. 1.800 | 38.2 % (measured spread) | worse, beyond 38.2 % |
| rr-1k | rtt_p999_us | 3146 | 4981 | +58.3 % | 1.500 .. 1.667 | 50 % (measured spread) | worse, beyond 50 % |
