# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=no_gather

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.9, 42.8, 42.9, 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 3.68/3.83/3.61 | AC on, profile performance, governor performance x4, load 5.28/4.36/3.87 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-no-gather/bench-release --rounds 6 --out runs/options/wait-no-gather-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k messages_per_s: -28.1 % (threshold 6 %)
* oneway-1k cpu_ns_per_unit: +49.4 % (threshold 6 %)
* oneway-1k-consume messages_per_s: -11.8 % (threshold 11.2 %)
* oneway-1k-consume cpu_ns_per_unit: +19.7 % (threshold 6 %)
* rr-1k messages_per_s: -21.9 % (threshold 6 %)
* rr-1k cpu_ns_per_unit: +26.7 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 772728 | 555422 | -28.1 % | 0.715 .. 0.727 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3272 | 4889 | +49.4 % | 1.481 .. 1.511 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1084147 | 956653 | -11.8 % | 0.865 .. 0.891 | 11.2 % (measured spread) | worse, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2563 | 3068 | +19.7 % | 1.182 .. 1.212 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | messages_per_s | 500029 | 390417 | -21.9 % | 0.776 .. 0.785 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6447 | 8169 | +26.7 % | 1.259 .. 1.272 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 3539 | +35.0 % | 1.300 .. 1.400 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 4194 | +33.3 % | 1.231 .. 1.333 | 50 % (measured spread) | within |
