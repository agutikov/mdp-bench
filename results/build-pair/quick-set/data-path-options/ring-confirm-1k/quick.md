# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=sender_window=ring

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.9, 42.9, 42.9, 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 4.49/3.8/3.89 | AC on, profile performance, governor performance x4, load 5.48/4.3/4.05 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/ring/mdp-bench/build/bench-release --rounds 6 --out runs/options/ring-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 754984 | 859672 | +13.9 % | 1.118 .. 1.150 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3338 | 3124 | -6.4 % | 0.932 .. 0.950 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1064347 | 1193321 | +12.1 % | 1.094 .. 1.133 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2590 | 2305 | -11.0 % | 0.885 .. 0.905 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 488315 | 527014 | +7.9 % | 1.069 .. 1.084 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6583 | 6226 | -5.4 % | 0.941 .. 0.949 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2753 | 2621 | -4.8 % | 0.909 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3277 | -3.8 % | 0.857 .. 1.083 | 50 % (measured spread) | within |
