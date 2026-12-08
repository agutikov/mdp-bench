# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=confirmation_repeat_delay=300ms

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.8, 42.8, 42.9 | AC on, profile performance, governor performance x4, load 2.25/3.04/3.41 | AC on, profile performance, governor performance x4, load 3.07/3.1/3.39 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/repeat-300ms/bench-release --rounds 3 --out runs/options/repeat-300ms-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 772530 | 778742 | +0.8 % | 1.003 .. 1.018 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3278 | 3257 | -0.6 % | 0.989 .. 0.999 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1093739 | 1095815 | +0.2 % | 0.987 .. 1.010 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2543 | 2526 | -0.7 % | 0.989 .. 1.004 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 497543 | 499994 | +0.5 % | 1.002 .. 1.008 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6467 | 6441 | -0.4 % | 0.993 .. 0.997 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.923 .. 1.083 | 50 % (measured spread) | within |
