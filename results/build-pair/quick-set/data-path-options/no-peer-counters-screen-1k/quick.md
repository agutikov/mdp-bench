# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=peer_traffic_counters=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 3.99/3.79/3.68 | AC on, profile performance, governor performance x4, load 3.51/3.65/3.64 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/no-peer-counters/bench-release --rounds 3 --out runs/options/no-peer-counters-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 774229 | 779499 | +0.7 % | 1.002 .. 1.017 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3274 | 3201 | -2.2 % | 0.971 .. 0.979 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1080288 | 1121638 | +3.8 % | 1.037 .. 1.045 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2583 | 2439 | -5.6 % | 0.944 .. 0.956 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 498627 | 507905 | +1.9 % | 1.016 .. 1.023 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6463 | 6316 | -2.3 % | 0.976 .. 0.980 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3408 | +8.3 % | 1.000 .. 1.083 | 50 % (measured spread) | within |
