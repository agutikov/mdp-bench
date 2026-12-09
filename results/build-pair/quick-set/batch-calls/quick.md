# Quick set: A/B

A: mdp=f28d358c7fb8 bench=64f04356213b
B: mdp=79ab59a56463 bench=dd9c3c8f8bcf

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 183.8, 184.5, 185.1, 184.2, 183.2, 186 | AC on, profile performance, governor performance x8, load 7.48/8.42/6.16 | AC on, profile performance, governor performance x8, load 3.91/4.86/5.33 |

    run_benchmarks.sh quick build/sides/before-layout3/mdp-bench/build/bench-release build/sides/after/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/quick-batch-main

## Worse beyond the threshold

* rr-64 messages_per_s: -35.1 % (threshold 6 %)
* rr-64 cpu_ns_per_unit: +16.7 % (threshold 7.4 %)
* rr-64 rtt_p99_us: +20.0 % (threshold 12.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 37180 | 37529 | +0.9 % | 0.947 .. 1.099 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 105333 | 103386 | -1.8 % | 0.914 .. 1.054 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 28.67 | 27.65 | -3.6 % | 0.929 .. 1.077 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 45.05 | 45.05 | +0.0 % | 0.846 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 188612 | 122466 | -35.1 % | 0.645 .. 0.664 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 18173 | 21201 | +16.7 % | 1.162 .. 1.168 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 655.4 | 786.4 | +20.0 % | 1.200 .. 1.200 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 852 | +8.3 % | 1.083 .. 1.167 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 218083 | 217697 | -0.2 % | 0.995 .. 1.012 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 16101 | 16040 | -0.4 % | 0.991 .. 1.008 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 6816 | 6291 | -7.7 % | 0.923 .. 1.091 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7864 | +0.0 % | 1.000 .. 1.071 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 213444 | 212510 | -0.4 % | 0.983 .. 1.011 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 16326 | 16402 | +0.5 % | 0.990 .. 1.016 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 1.000 .. 1.100 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24438 | 24912 | +1.9 % | 0.917 .. 1.091 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 120273 | 107395 | -10.7 % | 0.887 .. 0.905 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 22317 | 23585 | +5.7 % | 1.050 .. 1.065 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 1180 | 1311 | +11.1 % | 1.111 .. 1.111 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 1704 | 1835 | +7.7 % | 1.077 .. 1.250 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 414888 | 418478 | +0.9 % | 0.988 .. 1.013 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 9371 | 8435 | -10.0 % | 0.898 .. 0.914 | 6 % (measured spread) | better, beyond 6 % |
| peers-16 | messages_per_s | 378369 | 379867 | +0.4 % | 0.990 .. 1.021 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9263 | 9145 | -1.3 % | 0.984 .. 0.998 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 46255 | 42666 | -7.8 % | 0.869 .. 0.950 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 34976 | 37950 | +8.5 % | 1.058 .. 1.117 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.125 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 37749 | 37592 | -0.4 % | 0.976 .. 1.014 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 55310 | 55448 | +0.2 % | 0.995 .. 1.014 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 60419 | 60498 | +0.1 % | 0.975 .. 1.043 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1769 | 1704 | -3.7 % | 0.929 .. 1.077 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2228 | 2228 | +0.0 % | 0.889 .. 1.125 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.838 | 1.842 | +0.2 % | 0.998 .. 1.003 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1518309 | 1508893 | -0.6 % | 0.985 .. 1.002 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1258556 | 1473447 | +17.1 % | 1.028 .. 1.335 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2151 | 1967 | -8.6 % | 0.842 .. 0.952 | 11.7 % (measured spread) | within |
