# Quick set: A/B

A: mdp=3c08667c8b4c bench=6651d6776ab3
B: mdp=7467788882a2 bench=8ebc148ce3a4

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 192.6, 192.1, 192.3, 180.2, 179.1, 192.5 | AC on, profile performance, governor performance x8, load 2.72/4.14/11.48 | AC on, profile performance, governor performance x8, load 4.66/4.34/6.58 |

    run_benchmarks.sh quick <repo>/build/sides/unoptimized-peer/mdp-bench/build/bench-release <repo>/build/sides/optimized/mdp-bench/build/bench-release --rounds 6 --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m --out <repo>/runs/headline

## Worse beyond the threshold

* bulk-1m payload_gbytes_per_s: -13.8 % (threshold 8 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 730.9 | 42867 | +5765.3 % | 56.087 .. 59.731 | 17.3 % (measured spread) | better, beyond 17.3 % |
| rr-1 | cpu_ns_per_unit | 211200 | 92216 | -56.3 % | 0.424 .. 0.444 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1 | rtt_p99_us | 2359 | 26.62 | -98.9 % | 0.010 .. 0.011 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-1 | rtt_p999_us | 2621 | 40.96 | -98.4 % | 0.016 .. 0.022 | 42.9 % (measured spread) | better, beyond 42.9 % |
| rr-64 | messages_per_s | 29530 | 121400 | +311.1 % | 4.042 .. 4.170 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 27780 | 21449 | -22.8 % | 0.738 .. 0.778 | 7.4 % (measured spread) | better, beyond 7.4 % |
| rr-64 | rtt_p99_us | 3146 | 786.4 | -75.0 % | 0.250 .. 0.250 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-64 | rtt_p999_us | 3408 | 950.3 | -72.1 % | 0.233 .. 0.423 | 29.7 % (measured spread) | better, beyond 29.7 % |
| rr-1024 | messages_per_s | 145981 | 213275 | +46.1 % | 1.442 .. 1.481 | 6.5 % (measured spread) | better, beyond 6.5 % |
| rr-1024 | cpu_ns_per_unit | 19341 | 16337 | -15.5 % | 0.839 .. 0.849 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024 | rtt_p99_us | 9437 | 7340 | -22.2 % | 0.667 .. 0.778 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 11534 | 8389 | -27.3 % | 0.683 .. 0.818 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 143598 | 208205 | +45.0 % | 1.450 .. 1.493 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 19694 | 16762 | -14.9 % | 0.830 .. 0.852 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | rtt_p99_us | 33554 | 23069 | -31.3 % | 0.667 .. 0.733 | 25.8 % (measured spread) | better, beyond 25.8 % |
| rr-4096 | rtt_p999_us | 37749 | 25166 | -33.3 % | 0.107 .. 0.687 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 10738 | 106578 | +892.6 % | 9.851 .. 10.022 | 14.3 % (measured spread) | better, beyond 14.3 % |
| loss-1 | cpu_ns_per_unit | 47297 | 23857 | -49.6 % | 0.492 .. 0.520 | 23.1 % (measured spread) | better, beyond 23.1 % |
| loss-1 | rtt_p99_us | 218104 | 1311 | -99.4 % | 0.006 .. 0.007 | 12.5 % (measured spread) | better, beyond 12.5 % |
| loss-1 | rtt_p999_us | 218104 | 1901 | -99.1 % | 0.008 .. 0.010 | 12.5 % (measured spread) | better, beyond 12.5 % |
| oneway-4k | messages_per_s | 277160 | 412591 | +48.9 % | 1.453 .. 1.495 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 9509 | 8513 | -10.5 % | 0.885 .. 0.919 | 6 % (measured spread) | better, beyond 6 % |
| peers-16 | messages_per_s | 273807 | 401837 | +46.8 % | 1.276 .. 1.890 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 14550 | 8795 | -39.6 % | 0.513 .. 0.639 | 17.6 % (measured spread) | better, beyond 17.6 % |
| mixed | messages_per_s | 19854 | 26524 | +33.6 % | 1.225 .. 1.480 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 56279 | 59306 | +5.4 % | 0.930 .. 1.136 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 37749 | 50332 | +33.3 % | 1.333 .. 1.342 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 41943 | 53132 | +26.7 % | 1.200 .. 1.399 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 28379 | 52531 | +85.1 % | 1.806 .. 1.907 | 6 % (measured spread) | better, beyond 6 % |
| rr-16k | cpu_ns_per_unit | 63871 | 63225 | -1.0 % | 0.979 .. 0.996 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 3408 | 1835 | -46.2 % | 0.538 .. 0.583 | 15.4 % (measured spread) | better, beyond 15.4 % |
| rr-16k | rtt_p999_us | 3801 | 2359 | -37.9 % | 0.600 .. 0.733 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.796 | 1.549 | -13.8 % | 0.682 .. 1.017 | 8 % (measured spread) | worse, beyond 8 % |
| bulk-1m | cpu_ns_per_unit | 1698650 | 1695170 | -0.2 % | 0.914 .. 1.089 | 5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| rr-4096 | a | 3 | excluded: noisy_neighbour: other work used 27% of the run's CPUs before the start (limit 20%) |
| bulk-1m | a | 3 | excluded: verdict_failed: bounded_memory |
