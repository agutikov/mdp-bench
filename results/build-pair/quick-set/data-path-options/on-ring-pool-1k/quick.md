# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=payload_pool_bytes=268435456

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43.1, 43.1, 43.1, 43, 43.1, 43.1 | AC on, profile performance, governor performance x4, load 4.01/3.88/3.86 | AC on, profile performance, governor performance x4, load 3.13/3.55/3.74 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/on-ring-pool/bench-release --rounds 6 --out runs/options/on-ring-pool-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 881135 | 936592 | +6.3 % | 1.054 .. 1.072 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3081 | 2825 | -8.3 % | 0.909 .. 0.926 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1208427 | 1324478 | +9.6 % | 1.068 .. 1.136 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2270 | 2065 | -9.0 % | 0.889 .. 0.929 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 540116 | 564384 | +4.5 % | 1.042 .. 1.050 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6108 | 5776 | -5.4 % | 0.942 .. 0.948 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.111 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
