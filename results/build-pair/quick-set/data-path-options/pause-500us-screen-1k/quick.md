# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=500us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 4.49/3.86/3.69 | AC on, profile performance, governor performance x4, load 3.1/3.59/3.61 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-500us/bench-release --rounds 3 --out runs/options/pause-500us-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 774503 | 785756 | +1.5 % | 1.001 .. 1.018 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3275 | 3132 | -4.4 % | 0.952 .. 0.962 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1088240 | 978219 | -10.1 % | 0.895 .. 0.900 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2528 | 2503 | -1.0 % | 0.981 .. 0.991 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 497504 | 486265 | -2.3 % | 0.974 .. 0.979 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6454 | 6243 | -3.3 % | 0.967 .. 0.968 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.909 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3146 | -7.7 % | 0.923 .. 0.923 | 50 % (measured spread) | within |
