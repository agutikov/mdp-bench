# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=jemalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.8, 42.8, 42.8, 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 3.04/3.67/3.95 | AC on, profile performance, governor performance x4, load 3.96/3.73/3.91 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/jemalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/jemalloc-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 775865 | 860399 | +10.9 % | 1.105 .. 1.117 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3270 | 2955 | -9.6 % | 0.896 .. 0.905 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1093606 | 1257440 | +15.0 % | 1.142 .. 1.163 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2542 | 2183 | -14.1 % | 0.855 .. 0.863 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 498943 | 528063 | +5.8 % | 1.055 .. 1.063 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6450 | 6065 | -6.0 % | 0.939 .. 0.941 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.909 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3277 | 3146 | -4.0 % | 0.846 .. 1.000 | 50 % (measured spread) | within |
