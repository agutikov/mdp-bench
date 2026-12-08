# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=gather_after_short_wait;send_wait_interval=50us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 3.71/4.15/3.88 | AC on, profile performance, governor performance x4, load 4.46/4.18/3.93 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-short/bench-release --rounds 3 --out runs/options/wait-short-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 765423 | 797901 | +4.2 % | 1.037 .. 1.043 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3307 | 3114 | -5.8 % | 0.942 .. 0.945 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1079706 | 1151714 | +6.7 % | 1.050 .. 1.071 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2554 | 2414 | -5.5 % | 0.942 .. 0.951 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 495228 | 497903 | +0.5 % | 0.998 .. 1.008 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6499 | 6469 | -0.5 % | 0.992 .. 1.002 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.909 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3408 | +8.3 % | 1.000 .. 1.083 | 50 % (measured spread) | within |
