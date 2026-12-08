# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_clock=call

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.8, 42.9 | AC on, profile performance, governor performance x4, load 3.37/3.3/3.47 | AC on, profile performance, governor performance x4, load 4.09/3.6/3.56 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/clock-call/bench-release --rounds 3 --out runs/options/clock-call-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 771024 | 781237 | +1.3 % | 1.011 .. 1.017 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3287 | 3196 | -2.8 % | 0.967 .. 0.972 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1093239 | 1100300 | +0.6 % | 1.006 .. 1.012 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2537 | 2450 | -3.4 % | 0.965 .. 0.973 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 497408 | 508187 | +2.2 % | 1.011 .. 1.024 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6463 | 6296 | -2.6 % | 0.968 .. 0.982 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2884 | +10.0 % | 1.000 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.000 | 50 % (measured spread) | within |
