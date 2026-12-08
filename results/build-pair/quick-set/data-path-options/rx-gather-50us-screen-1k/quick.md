# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=50us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.8, 42.8, 42.9 | AC on, profile performance, governor performance x4, load 3.47/3.72/3.66 | AC on, profile performance, governor performance x4, load 3.51/3.64/3.63 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-50us/bench-release --rounds 3 --out runs/options/rx-gather-50us-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 764747 | 801084 | +4.8 % | 1.044 .. 1.050 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3297 | 3147 | -4.5 % | 0.951 .. 0.957 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1080737 | 1012607 | -6.3 % | 0.933 .. 0.940 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2559 | 2382 | -7.0 % | 0.925 .. 0.936 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 496283 | 497829 | +0.3 % | 0.996 .. 1.003 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6477 | 6438 | -0.6 % | 0.994 .. 1.003 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 2884 | -8.3 % | 0.846 .. 1.000 | 50 % (measured spread) | within |
