# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=mimalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.8, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 4.86/4.65/4.23 | AC on, profile performance, governor performance x4, load 6.15/5.13/4.45 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/mimalloc/mdp-bench/build/bench-release --rounds 3 --out runs/options/mimalloc-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 757640 | 849332 | +12.1 % | 1.115 .. 1.133 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3334 | 2960 | -11.2 % | 0.887 .. 0.890 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1070044 | 1214771 | +13.5 % | 1.134 .. 1.143 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2598 | 2263 | -12.9 % | 0.870 .. 0.883 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 487524 | 530418 | +8.8 % | 1.081 .. 1.089 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6555 | 6049 | -7.7 % | 0.920 .. 0.924 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2884 | 2621 | -9.1 % | 0.909 .. 0.909 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3408 | +0.0 % | 0.923 .. 1.000 | 50 % (measured spread) | within |
