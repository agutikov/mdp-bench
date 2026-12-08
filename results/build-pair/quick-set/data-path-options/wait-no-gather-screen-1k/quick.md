# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=no_gather

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 4.35/4.53/3.61 | AC on, profile performance, governor performance x4, load 4.38/4.5/3.72 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-no-gather/bench-release --rounds 3 --out runs/options/wait-no-gather-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k messages_per_s: -27.2 % (threshold 6 %)
* oneway-1k cpu_ns_per_unit: +47.6 % (threshold 6 %)
* oneway-1k-consume messages_per_s: -11.8 % (threshold 11.2 %)
* oneway-1k-consume cpu_ns_per_unit: +20.0 % (threshold 6 %)
* rr-1k messages_per_s: -21.6 % (threshold 6 %)
* rr-1k cpu_ns_per_unit: +26.1 % (threshold 6 %)
* rr-1k rtt_p99_us: +40.0 % (threshold 38.2 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 766905 | 558398 | -27.2 % | 0.727 .. 0.734 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3291 | 4858 | +47.6 % | 1.464 .. 1.477 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1084112 | 956044 | -11.8 % | 0.871 .. 0.906 | 11.2 % (measured spread) | worse, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2562 | 3073 | +20.0 % | 1.182 .. 1.222 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | messages_per_s | 497182 | 389864 | -21.6 % | 0.781 .. 0.789 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6467 | 8154 | +26.1 % | 1.250 .. 1.269 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 3670 | +40.0 % | 1.300 .. 1.400 | 38.2 % (measured spread) | worse, beyond 38.2 % |
| rr-1k | rtt_p999_us | 3146 | 4194 | +33.3 % | 1.231 .. 1.333 | 50 % (measured spread) | within |
