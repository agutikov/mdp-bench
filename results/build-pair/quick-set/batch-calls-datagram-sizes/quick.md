# Quick set: A/B

A: mdp=f28d358c7fb8 bench=64f04356213b
B: mdp=79ab59a56463 bench=dd9c3c8f8bcf

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 85.7, 85.7, 85.9, 85.7, 85.7, 85.7 | AC on, profile performance, governor performance x4, load 3.91/4.86/5.33 | AC on, profile performance, governor performance x4, load 4.7/4.53/4.94 |

    run_benchmarks.sh quick build/sides/before-layout3/mdp-bench/build/bench-release build/sides/after/mdp-bench/build/bench-release --no-build --rounds 6 --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --out runs/quick-batch-sizes

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 1256200 | 1301631 | +3.6 % | 1.017 .. 1.063 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3108 | 3006 | -3.3 % | 0.938 .. 0.989 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 2771576 | 2854801 | +3.0 % | 0.990 .. 1.105 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 1354 | 1322 | -2.3 % | 0.915 .. 1.012 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 680023 | 685019 | +0.7 % | 0.988 .. 1.027 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 5052 | 4967 | -1.7 % | 0.976 .. 0.994 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2359 | 2359 | +0.0 % | 0.900 .. 1.111 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 2884 | 2621 | -9.1 % | 0.909 .. 1.000 | 50 % (measured spread) | within |
| oneway-8k | messages_per_s | 217703 | 219220 | +0.7 % | 0.999 .. 1.013 | 6 % (measured spread) | within |
| oneway-8k | cpu_ns_per_unit | 16152 | 15400 | -4.7 % | 0.947 .. 0.958 | 6 % (measured spread) | within |
| oneway-8k-consume | messages_per_s | 711077 | 877532 | +23.4 % | 1.019 .. 1.288 | 54.5 % (measured spread) | within |
| oneway-8k-consume | cpu_ns_per_unit | 3586 | 3069 | -14.4 % | 0.821 .. 0.967 | 24.8 % (measured spread) | within |
| rr-8k | messages_per_s | 112696 | 112731 | +0.0 % | 0.996 .. 1.003 | 6 % (measured spread) | within |
| rr-8k | cpu_ns_per_unit | 29496 | 29096 | -1.4 % | 0.979 .. 0.993 | 6 % (measured spread) | within |
| rr-8k | rtt_p99_us | 6029 | 5767 | -4.3 % | 0.846 .. 1.000 | 16.7 % (measured spread) | within |
| rr-8k | rtt_p999_us | 7602 | 7340 | -3.4 % | 0.933 .. 1.071 | 64.3 % (measured spread) | within |
