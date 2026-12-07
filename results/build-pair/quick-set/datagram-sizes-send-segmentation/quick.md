# Quick set: A/B

A: mdp=c0e21d622570 bench=d0026b9205fb
B: mdp=04382f4fd489 bench=8e4f9d8ed32d

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 85, 85, 85.1, 85, 84.9, 85.1 | AC on, profile performance, governor performance x4, load 3.76/4.13/4.06 | AC on, profile performance, governor performance x4, load 3.05/3.77/3.98 |

    run_benchmarks.sh quick build/sides/s18-before/mdp-bench/build/bench-release build/sides/s18-gso-final/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/s18-sizes-seg --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 580238 | 748674 | +29.0 % | 1.125 .. 1.415 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3986 | 3394 | -14.8 % | 0.773 .. 0.997 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 598257 | 982959 | +64.3 % | 1.615 .. 1.670 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | cpu_ns_per_unit | 3472 | 2516 | -27.5 % | 0.711 .. 0.729 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 383915 | 462192 | +20.4 % | 1.196 .. 1.216 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 7637 | 6615 | -13.4 % | 0.861 .. 0.869 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 4194 | 3015 | -28.1 % | 0.687 .. 0.800 | 25.8 % (measured spread) | better, beyond 25.8 % |
| rr-1k | rtt_p999_us | 4981 | 3670 | -26.3 % | 0.700 .. 0.778 | 42.2 % (measured spread) | within |
| oneway-8k | messages_per_s | 200538 | 196145 | -2.2 % | 0.973 .. 0.985 | 6 % (measured spread) | within |
| oneway-8k | cpu_ns_per_unit | 13044 | 11907 | -8.7 % | 0.910 .. 0.917 | 6 % (measured spread) | better, beyond 6 % |
| oneway-8k-consume | messages_per_s | 338510 | 729454 | +115.5 % | 2.101 .. 2.248 | 54.5 % (measured spread) | better, beyond 54.5 % |
| oneway-8k-consume | cpu_ns_per_unit | 5301 | 3669 | -30.8 % | 0.683 .. 0.699 | 24.8 % (measured spread) | better, beyond 24.8 % |
| rr-8k | messages_per_s | 107730 | 109409 | +1.6 % | 1.004 .. 1.022 | 6 % (measured spread) | within |
| rr-8k | cpu_ns_per_unit | 25507 | 23995 | -5.9 % | 0.934 .. 0.949 | 6 % (measured spread) | within |
| rr-8k | rtt_p99_us | 6816 | 6816 | +0.0 % | 1.000 .. 1.083 | 16.7 % (measured spread) | within |
| rr-8k | rtt_p999_us | 7864 | 7864 | +0.0 % | 0.925 .. 1.000 | 64.3 % (measured spread) | within |
