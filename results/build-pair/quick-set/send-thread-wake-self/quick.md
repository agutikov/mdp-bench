# Quick set: A/B

A: mdp=de3f8f3c8af1 bench=1a445e8ffa31
B: mdp=de3f8f3c8af1 bench=1a445e8ffa31

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 82.6, 85.6, 84.4, 82.9, 81.7, 81.9 | AC on, profile performance, governor performance x8, load 3.4/3.85/3.41 | AC on, profile performance, governor performance x8, load 5.92/5.18/4.28 |

    run_benchmarks.sh quick <repo>/build/sides/wake-before/mdp-bench/build/bench-release <repo>/build/sides/wake-before/mdp-bench/build/bench-release --no-build --only rr-1024,rr-4096,oneway-4k,peers-16 --rounds 6 --out runs/quick-wake-self-1

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 188969 | 189430 | +0.2 % | 0.995 .. 1.009 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15419 | 15397 | -0.1 % | 0.996 .. 1.001 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 0.929 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 0.889 .. 1.125 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 186851 | 187237 | +0.2 % | 0.993 .. 1.005 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 15615 | 15616 | +0.0 % | 0.997 .. 1.002 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 25166 | 25166 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 27263 | 27088 | -0.6 % | 0.967 .. 1.077 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 332092 | 330185 | -0.6 % | 0.986 .. 1.004 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 7877 | 7893 | +0.2 % | 0.998 .. 1.011 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 347873 | 339862 | -2.3 % | 0.857 .. 1.067 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 11125 | 11096 | -0.3 % | 0.992 .. 1.019 | 16.4 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 6 | excluded: placement: Cpus_allowed_list differs from 0,2,4,6,8,10,12,14: {'req16': '16'} |
