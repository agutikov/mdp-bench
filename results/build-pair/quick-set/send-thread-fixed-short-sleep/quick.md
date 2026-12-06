# Quick set: A/B

A: mdp=de3f8f3c8af1 bench=1a445e8ffa31
B: mdp=d4f41acf34da bench=1a445e8ffa31

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 4 | 85.7, 85.6, 85.7, 85.7 | AC on, profile performance, governor performance x4, load 2.9/4.47/4.09 | AC on, profile performance, governor performance x4, load 3.98/4.03/4.01 |

    run_benchmarks.sh quick <repo>/build/sides/wake-before/mdp-bench/build/bench-release <repo>/build/sides/wake-sleep20/mdp-bench/build/bench-release --no-build --only rr-1,rr-64,rr-1024,rr-4096,oneway-4k --rounds 4 --out runs/quick-wake-sleep20-1

## Worse beyond the threshold

* rr-1024 cpu_ns_per_unit: +8.3 % (threshold 6 %)
* rr-4096 messages_per_s: -6.2 % (threshold 6 %)
* rr-4096 cpu_ns_per_unit: +8.4 % (threshold 6 %)
* oneway-4k cpu_ns_per_unit: +10.8 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 716.2 | 9754 | +1261.9 % | 13.133 .. 14.156 | 11.5 % (measured spread) | better, beyond 11.5 % |
| rr-1 | cpu_ns_per_unit | 185046 | 45676 | -75.3 % | 0.239 .. 0.251 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1 | rtt_p99_us | 2359 | 163.8 | -93.1 % | 0.069 .. 0.069 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-1 | rtt_p999_us | 2621 | 262.1 | -90.0 % | 0.075 .. 0.113 | 42.9 % (measured spread) | better, beyond 42.9 % |
| rr-64 | messages_per_s | 34074 | 158993 | +366.6 % | 4.511 .. 4.792 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 24422 | 17810 | -27.1 % | 0.710 .. 0.776 | 6.6 % (measured spread) | better, beyond 6.6 % |
| rr-64 | rtt_p99_us | 2884 | 655.4 | -77.3 % | 0.205 .. 0.273 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-64 | rtt_p999_us | 3146 | 852 | -72.9 % | 0.229 .. 0.375 | 14.3 % (measured spread) | better, beyond 14.3 % |
| rr-1024 | messages_per_s | 186118 | 174286 | -6.4 % | 0.935 .. 0.944 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15555 | 16839 | +8.3 % | 1.079 .. 1.085 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024 | rtt_p99_us | 7340 | 8913 | +21.4 % | 1.143 .. 1.286 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8913 | 9437 | +5.9 % | 1.000 .. 1.200 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 182334 | 171089 | -6.2 % | 0.930 .. 0.941 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 15820 | 17152 | +8.4 % | 1.075 .. 1.085 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | rtt_p99_us | 26214 | 28312 | +8.0 % | 1.077 .. 1.083 | 12.5 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 27263 | 30001 | +10.0 % | 1.071 .. 1.142 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 326763 | 318730 | -2.5 % | 0.963 .. 0.982 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 7975 | 8839 | +10.8 % | 1.105 .. 1.112 | 6 % (measured spread) | worse, beyond 6 % |
