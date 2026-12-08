# Quick set: A/B

A: mdp=d069d0143186 bench=5e581b6c354c
B: mdp=96fa5f022583 bench=ff3c1fde5e30

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 186.6, 185.2, 185.7, 184.7, 184.9, 184.8 | AC on, profile performance, governor performance x8, load 2.98/3.67/3.77 | AC on, profile performance, governor performance x8, load 4.57/4.99/4.56 |

    run_benchmarks.sh quick build/sides/engine-before/mdp-bench/build/bench-release build/sides/engine-after/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/quick-engine

## Worse beyond the threshold

* rr-1 cpu_ns_per_unit: +72.9 % (threshold 10.9 %)
* rr-64 cpu_ns_per_unit: +36.8 % (threshold 7.4 %)
* rr-1024 cpu_ns_per_unit: +21.8 % (threshold 6 %)
* rr-4096 cpu_ns_per_unit: +20.6 % (threshold 6 %)
* loss-1 cpu_ns_per_unit: +54.0 % (threshold 23.1 %)
* oneway-4k cpu_ns_per_unit: +55.8 % (threshold 6 %)
* rr-16k cpu_ns_per_unit: +24.9 % (threshold 8.8 %)
* bulk-1m cpu_ns_per_unit: +9.2 % (threshold 5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28974 | 37819 | +30.5 % | 1.288 .. 1.342 | 17.3 % (measured spread) | better, beyond 17.3 % |
| rr-1 | cpu_ns_per_unit | 59979 | 103716 | +72.9 % | 1.684 .. 1.737 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1 | rtt_p99_us | 36.86 | 27.65 | -25.0 % | 0.722 .. 0.778 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-1 | rtt_p999_us | 262.1 | 43.01 | -83.6 % | 0.156 .. 0.187 | 42.9 % (measured spread) | better, beyond 42.9 % |
| rr-64 | messages_per_s | 123579 | 156956 | +27.0 % | 1.251 .. 1.297 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14223 | 19458 | +36.8 % | 1.324 .. 1.382 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 720.9 | +0.0 % | 0.909 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 819.2 | 950.3 | +16.0 % | 1.000 .. 1.250 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 211738 | 207821 | -1.8 % | 0.978 .. 0.988 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13277 | 16168 | +21.8 % | 1.212 .. 1.224 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024 | rtt_p99_us | 6816 | 7864 | +15.4 % | 1.077 .. 1.154 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 9437 | +20.0 % | 1.067 .. 1.200 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 208601 | 206804 | -0.9 % | 0.977 .. 1.009 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13426 | 16194 | +20.6 % | 1.201 .. 1.245 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | rtt_p99_us | 23069 | 25166 | +9.1 % | 1.000 .. 1.102 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 23069 | 27197 | +17.9 % | 1.067 .. 1.194 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 115817 | 119030 | +2.8 % | 1.009 .. 1.040 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 15012 | 23119 | +54.0 % | 1.534 .. 1.548 | 23.1 % (measured spread) | worse, beyond 23.1 % |
| loss-1 | rtt_p99_us | 1311 | 1311 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 1704 | 1704 | +0.0 % | 0.867 .. 1.154 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 368339 | 382446 | +3.8 % | 1.027 .. 1.044 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6544 | 10193 | +55.8 % | 1.548 .. 1.577 | 6 % (measured spread) | worse, beyond 6 % |
| peers-16 | messages_per_s | 406128 | 396661 | -2.3 % | 0.954 .. 0.983 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9083 | 9702 | +6.8 % | 1.064 .. 1.074 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 59856 | 55074 | -8.0 % | 0.874 .. 1.159 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 25257 | 31861 | +26.1 % | 1.133 .. 1.335 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.125 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 54504 | 54883 | +0.7 % | 0.983 .. 1.025 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 48880 | 61036 | +24.9 % | 1.215 .. 1.295 | 8.8 % (measured spread) | worse, beyond 8.8 % |
| rr-16k | rtt_p99_us | 1704 | 1835 | +7.7 % | 0.929 .. 1.077 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.111 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.836 | 1.842 | +0.3 % | 1.001 .. 1.006 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1417991 | 1548872 | +9.2 % | 1.090 .. 1.094 | 5 % (measured spread) | worse, beyond 5 % |
| oneway-4k-consume | messages_per_s | 1056783 | 1291054 | +22.2 % | 1.201 .. 1.243 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2652 | 2708 | +2.1 % | 1.013 .. 1.030 | 11.7 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| loss-1 | b | 2 | excluded: verdict_failed: bounded_memory |
| peers-16 | a | 1 | excluded: verdict_failed: bounded_memory |
