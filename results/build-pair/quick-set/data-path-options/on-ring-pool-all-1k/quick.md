# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=payload_pool_bytes=268435456

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43.1, 43.1, 43, 43.1, 43.1, 43.1 | AC on, profile performance, governor performance x4, load 3.49/3.32/3.33 | AC on, profile performance, governor performance x4, load 3.33/3.42/3.38 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/on-ring-pool/bench-release --rounds 6 --out runs/options/on-ring-pool-all-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 881901 | 940583 | +6.7 % | 1.060 .. 1.077 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3074 | 2806 | -8.7 % | 0.905 .. 0.918 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1230333 | 1326475 | +7.8 % | 1.068 .. 1.098 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2246 | 2064 | -8.1 % | 0.907 .. 0.923 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 539991 | 566253 | +4.9 % | 1.044 .. 1.051 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6087 | 5752 | -5.5 % | 0.943 .. 0.950 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
