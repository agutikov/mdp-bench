# Quick set: A/B

A: mdp=d069d0143186 bench=5e581b6c354c
B: mdp=96fa5f022583 bench=ff3c1fde5e30

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 85.1, 85.1, 85.3, 85.2, 85.2, 85.2 | AC on, profile performance, governor performance x4, load 4.57/4.99/4.56 | AC on, profile performance, governor performance x4, load 3.67/3.69/4.07 |

    run_benchmarks.sh quick build/sides/engine-before/mdp-bench/build/bench-release build/sides/engine-after/mdp-bench/build/bench-release --no-build --rounds 6 --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --out runs/quick-engine-datagram-sizes

## Worse beyond the threshold

* oneway-1k cpu_ns_per_unit: +25.8 % (threshold 6 %)
* oneway-8k cpu_ns_per_unit: +46.8 % (threshold 6 %)
* rr-8k cpu_ns_per_unit: +25.7 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 868380 | 969388 | +11.6 % | 1.102 .. 1.144 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3053 | 3841 | +25.8 % | 1.232 .. 1.268 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1201106 | 1767386 | +47.1 % | 1.448 .. 1.498 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2310 | 2043 | -11.5 % | 0.874 .. 0.902 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 536630 | 511174 | -4.7 % | 0.949 .. 0.957 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6107 | 6141 | +0.6 % | 1.000 .. 1.012 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2884 | +10.0 % | 1.100 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3539 | +12.5 % | 1.083 .. 1.167 | 50 % (measured spread) | within |
| oneway-8k | messages_per_s | 203939 | 209725 | +2.8 % | 1.023 .. 1.035 | 6 % (measured spread) | within |
| oneway-8k | cpu_ns_per_unit | 11445 | 16798 | +46.8 % | 1.449 .. 1.474 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-8k-consume | messages_per_s | 813376 | 853476 | +4.9 % | 1.029 .. 1.062 | 54.5 % (measured spread) | within |
| oneway-8k-consume | cpu_ns_per_unit | 3489 | 4028 | +15.4 % | 1.132 .. 1.180 | 24.8 % (measured spread) | within |
| rr-8k | messages_per_s | 110927 | 113480 | +2.3 % | 1.017 .. 1.040 | 6 % (measured spread) | within |
| rr-8k | cpu_ns_per_unit | 23593 | 29652 | +25.7 % | 1.233 .. 1.270 | 6 % (measured spread) | worse, beyond 6 % |
| rr-8k | rtt_p99_us | 6816 | 6816 | +0.0 % | 0.923 .. 1.000 | 16.7 % (measured spread) | within |
| rr-8k | rtt_p999_us | 7864 | 7864 | +0.0 % | 0.875 .. 1.067 | 64.3 % (measured spread) | within |
