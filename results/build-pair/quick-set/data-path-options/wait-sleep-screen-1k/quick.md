# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=fixed_sleep;send_wait_pause=20us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 3.64/3.65/3.72 | AC on, profile performance, governor performance x4, load 4.44/3.86/3.78 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-sleep/bench-release --rounds 3 --out runs/options/wait-sleep-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k cpu_ns_per_unit: +10.6 % (threshold 6 %)
* rr-1k messages_per_s: -7.7 % (threshold 6 %)
* rr-1k cpu_ns_per_unit: +8.5 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 769464 | 729312 | -5.2 % | 0.939 .. 0.956 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3281 | 3627 | +10.6 % | 1.100 .. 1.108 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1093641 | 1166148 | +6.6 % | 1.058 .. 1.088 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2539 | 2637 | +3.9 % | 1.035 .. 1.045 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 497990 | 459755 | -7.7 % | 0.921 .. 0.923 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6472 | 7019 | +8.5 % | 1.081 .. 1.087 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2884 | +10.0 % | 1.100 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3408 | +8.3 % | 1.083 .. 1.167 | 50 % (measured spread) | within |
