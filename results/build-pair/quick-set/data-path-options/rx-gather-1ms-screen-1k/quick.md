# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=1000us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 3.73/3.64/3.65 | AC on, profile performance, governor performance x4, load 3.61/3.6/3.63 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-1ms/bench-release --rounds 3 --out runs/options/rx-gather-1ms-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k messages_per_s: -23.8 % (threshold 6 %)
* oneway-1k-consume messages_per_s: -49.9 % (threshold 11.2 %)
* rr-1k messages_per_s: -37.1 % (threshold 6 %)
* rr-1k rtt_p99_us: +80.0 % (threshold 38.2 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 771129 | 587551 | -23.8 % | 0.759 .. 0.768 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3288 | 3020 | -8.2 % | 0.918 .. 0.918 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1086126 | 543915 | -49.9 % | 0.500 .. 0.501 | 11.2 % (measured spread) | worse, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2545 | 2625 | +3.2 % | 1.028 .. 1.051 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 497919 | 313427 | -37.1 % | 0.629 .. 0.635 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6460 | 6667 | +3.2 % | 1.027 .. 1.037 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 4719 | +80.0 % | 1.800 .. 1.800 | 38.2 % (measured spread) | worse, beyond 38.2 % |
| rr-1k | rtt_p999_us | 3408 | 4719 | +38.5 % | 1.385 .. 1.667 | 50 % (measured spread) | within |
