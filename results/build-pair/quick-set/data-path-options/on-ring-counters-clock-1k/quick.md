# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=peer_traffic_counters=false;receive_clock=call

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43, 43, 43, 43, 43, 43 | AC on, profile performance, governor performance x4, load 3.38/3.54/3.66 | AC on, profile performance, governor performance x4, load 4.06/3.62/3.64 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/on-ring-counters-clock/bench-release --rounds 6 --out runs/options/on-ring-counters-clock-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 882824 | 888328 | +0.6 % | 1.002 .. 1.024 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3083 | 2986 | -3.1 % | 0.954 .. 0.974 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1211818 | 1290779 | +6.5 % | 1.050 .. 1.090 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2277 | 2122 | -6.8 % | 0.915 .. 0.946 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 539801 | 555090 | +2.8 % | 1.022 .. 1.035 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6099 | 5875 | -3.7 % | 0.954 .. 0.966 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.111 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.000 | 50 % (measured spread) | within |
