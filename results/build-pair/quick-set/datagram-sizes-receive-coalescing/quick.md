# Quick set: A/B

A: mdp=04382f4fd489 bench=8e4f9d8ed32d
B: mdp=e05920a06da3 bench=8e4f9d8ed32d

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 85, 85.1, 85, 85.1, 85, 85 | AC on, profile performance, governor performance x4, load 3.05/3.77/3.98 | AC on, profile performance, governor performance x4, load 3.52/3.42/3.69 |

    run_benchmarks.sh quick build/sides/s18-gso-final/mdp-bench/build/bench-release build/sides/s18-gro/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/s18-sizes-gro --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 752659 | 783974 | +4.2 % | 1.037 .. 1.063 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3378 | 3184 | -5.7 % | 0.925 .. 0.945 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 986704 | 1080070 | +9.5 % | 1.076 .. 1.136 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | cpu_ns_per_unit | 2504 | 2517 | +0.5 % | 0.990 .. 1.014 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 463621 | 509186 | +9.8 % | 1.096 .. 1.101 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6580 | 6278 | -4.6 % | 0.951 .. 0.956 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2884 | 2621 | -9.1 % | 0.833 .. 1.000 | 25.8 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3670 | 3277 | -10.7 % | 0.857 .. 1.000 | 42.2 % (measured spread) | within |
| oneway-8k | messages_per_s | 196104 | 197166 | +0.5 % | 1.002 .. 1.011 | 6 % (measured spread) | within |
| oneway-8k | cpu_ns_per_unit | 11924 | 11670 | -2.1 % | 0.971 .. 0.987 | 6 % (measured spread) | within |
| oneway-8k-consume | messages_per_s | 725460 | 763123 | +5.2 % | 1.029 .. 1.074 | 54.5 % (measured spread) | within |
| oneway-8k-consume | cpu_ns_per_unit | 3691 | 3641 | -1.4 % | 0.971 .. 1.006 | 24.8 % (measured spread) | within |
| rr-8k | messages_per_s | 109044 | 108685 | -0.3 % | 0.985 .. 1.003 | 6 % (measured spread) | within |
| rr-8k | cpu_ns_per_unit | 23996 | 23800 | -0.8 % | 0.976 .. 1.014 | 6 % (measured spread) | within |
| rr-8k | rtt_p99_us | 6816 | 6816 | +0.0 % | 1.000 .. 1.000 | 16.7 % (measured spread) | within |
| rr-8k | rtt_p999_us | 7864 | 7864 | +0.0 % | 0.937 .. 1.000 | 64.3 % (measured spread) | within |
