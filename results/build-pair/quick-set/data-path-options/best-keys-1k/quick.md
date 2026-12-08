# Quick set: A/B

A: mdp=ac86b82c7210 bench=9fe28770a939
B: mdp=ac86b82c7210 bench=9fe28770a939 config=send_wait=gather_after_round;peer_traffic_counters=false;receive_clock=call

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43, 43, 43, 43, 43, 43.1 | AC on, profile performance, governor performance x4, load 3.7/5.86/5.92 | AC on, profile performance, governor performance x4, load 2.82/4.21/5.22 |

    run_benchmarks.sh quick build/sides/closing/mdp-bench/build/bench-release build/sides/best-keys/bench-release --rounds 6 --out runs/options/best-keys-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 873765 | 900870 | +3.1 % | 1.023 .. 1.037 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3033 | 2873 | -5.3 % | 0.933 .. 0.949 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1204435 | 1316185 | +9.3 % | 1.081 .. 1.137 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2300 | 2056 | -10.6 % | 0.872 .. 0.900 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 541939 | 552651 | +2.0 % | 1.013 .. 1.021 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6048 | 5847 | -3.3 % | 0.963 .. 0.973 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.091 | 50 % (measured spread) | within |
