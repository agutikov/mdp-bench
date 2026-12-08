# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=send_wait=gather_after_round;payload_pool_bytes=268435456;peer_traffic_counters=false;receive_clock=call

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43.1, 43.1, 43.1, 43.1, 43.1, 43.1 | AC on, profile performance, governor performance x4, load 3.69/3.58/3.46 | AC on, profile performance, governor performance x4, load 3.68/3.64/3.52 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/combined/bench-release --rounds 6 --out runs/options/combined-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 882746 | 956736 | +8.4 % | 1.074 .. 1.097 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3089 | 2654 | -14.1 % | 0.855 .. 0.868 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1230500 | 1375872 | +11.8 % | 1.108 .. 1.165 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2247 | 1899 | -15.5 % | 0.828 .. 0.850 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 540964 | 582883 | +7.7 % | 1.073 .. 1.086 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6091 | 5526 | -9.3 % | 0.903 .. 0.912 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.111 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
