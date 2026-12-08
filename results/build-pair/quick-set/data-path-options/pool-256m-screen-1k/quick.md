# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=payload_pool_bytes=268435456

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 4.46/4.72/4.57 | AC on, profile performance, governor performance x4, load 4.28/4.55/4.53 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pool-256m/bench-release --rounds 3 --out runs/options/pool-256m-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 752123 | 781568 | +3.9 % | 1.021 .. 1.043 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3347 | 3147 | -6.0 % | 0.940 .. 0.944 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1058643 | 1124509 | +6.2 % | 1.055 .. 1.065 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2610 | 2386 | -8.6 % | 0.912 .. 0.917 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 488554 | 505754 | +3.5 % | 1.021 .. 1.038 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6582 | 6270 | -4.7 % | 0.950 .. 0.961 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2884 | +10.0 % | 1.000 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3408 | +0.0 % | 0.929 .. 1.083 | 50 % (measured spread) | within |
