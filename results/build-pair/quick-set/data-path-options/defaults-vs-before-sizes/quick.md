# Quick set: A/B

A: mdp=066f7a6539db bench=9fe28770a939
B: mdp=ac86b82c7210 bench=9fe28770a939

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 85.2, 85.3, 85.2, 85.2, 85.2, 85.2 | AC on, profile performance, governor performance x4, load 3.07/3.15/3.51 | AC on, profile performance, governor performance x4, load 3.17/3.52/3.6 |

    run_benchmarks.sh quick build/sides/before/mdp-bench/build/bench-release build/sides/closing/mdp-bench/build/bench-release --rounds 6 --out runs/options/closing-vs-before-sizes --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 786782 | 875223 | +11.2 % | 1.093 .. 1.117 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3171 | 3048 | -3.9 % | 0.949 .. 0.967 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1074731 | 1192043 | +10.9 % | 1.084 .. 1.145 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2526 | 2314 | -8.4 % | 0.907 .. 0.931 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 508285 | 540273 | +6.3 % | 1.061 .. 1.069 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6269 | 6041 | -3.6 % | 0.962 .. 0.966 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.923 .. 1.000 | 50 % (measured spread) | within |
| oneway-8k | messages_per_s | 197532 | 204918 | +3.7 % | 1.029 .. 1.042 | 6 % (measured spread) | within |
| oneway-8k | cpu_ns_per_unit | 11631 | 11438 | -1.7 % | 0.976 .. 0.987 | 6 % (measured spread) | within |
| oneway-8k-consume | messages_per_s | 762068 | 803517 | +5.4 % | 1.037 .. 1.080 | 54.5 % (measured spread) | within |
| oneway-8k-consume | cpu_ns_per_unit | 3633 | 3510 | -3.4 % | 0.946 .. 0.972 | 24.8 % (measured spread) | within |
| rr-8k | messages_per_s | 109334 | 112085 | +2.5 % | 1.006 .. 1.035 | 6 % (measured spread) | within |
| rr-8k | cpu_ns_per_unit | 23694 | 23366 | -1.4 % | 0.976 .. 0.998 | 6 % (measured spread) | within |
| rr-8k | rtt_p99_us | 6816 | 6816 | +0.0 % | 1.000 .. 1.000 | 16.7 % (measured spread) | within |
| rr-8k | rtt_p999_us | 7864 | 7602 | -3.3 % | 0.933 .. 1.000 | 64.3 % (measured spread) | within |
