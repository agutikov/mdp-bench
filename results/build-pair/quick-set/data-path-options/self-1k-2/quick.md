# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.8, 42.8, 42.8, 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 4.1/2.75/2.36 | AC on, profile performance, governor performance x4, load 3.88/3.57/2.81 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/new/mdp-bench/build/bench-release --rounds 6 --out runs/options/self-1k-2 --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 771091 | 773102 | +0.3 % | 0.989 .. 1.012 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3287 | 3277 | -0.3 % | 0.994 .. 1.004 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1085898 | 1089583 | +0.3 % | 0.982 .. 1.037 | 6 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2538 | 2540 | +0.1 % | 0.992 .. 1.007 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 498276 | 498180 | -0.0 % | 0.995 .. 1.003 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6456 | 6456 | -0.0 % | 0.997 .. 1.002 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.909 .. 1.100 | 25.8 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3277 | +4.2 % | 1.000 .. 1.250 | 42.2 % (measured spread) | within |
