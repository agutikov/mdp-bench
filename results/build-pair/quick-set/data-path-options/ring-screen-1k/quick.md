# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=sender_window=ring

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.8, 42.9 | AC on, profile performance, governor performance x4, load 4.29/3.84/3.67 | AC on, profile performance, governor performance x4, load 3.37/3.68/3.64 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/ring/mdp-bench/build/bench-release --rounds 3 --out runs/options/ring-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 766871 | 886238 | +15.6 % | 1.144 .. 1.161 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3293 | 3082 | -6.4 % | 0.917 .. 0.939 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1093988 | 1218257 | +11.4 % | 1.105 .. 1.121 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2544 | 2244 | -11.8 % | 0.882 .. 0.900 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 497768 | 540158 | +8.5 % | 1.082 .. 1.086 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6484 | 6110 | -5.8 % | 0.941 .. 0.942 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
