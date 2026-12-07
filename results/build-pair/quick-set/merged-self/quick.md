# Quick set: A/B

A: mdp=e8c66d10f066 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 209.7, 210.8, 208.9, 221.2, 208.8, 208.9 | AC on, profile performance, governor performance x8, load 3.69/3.76/3.83 | AC on, profile performance, governor performance x8, load 3.49/3.58/3.72 |

    run_benchmarks.sh quick build/sides/s17-merged/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s17-self-full

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29067 | 29107 | +0.1 % | 0.989 .. 1.004 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60016 | 59957 | -0.1 % | 0.993 .. 1.016 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 128273 | 128623 | +0.3 % | 0.995 .. 1.012 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 15828 | 15821 | -0.0 % | 0.992 .. 1.005 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 852 | 852 | +0.0 % | 0.929 .. 1.077 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 195325 | 195441 | +0.1 % | 0.996 .. 1.015 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15138 | 15147 | +0.1 % | 0.996 .. 1.004 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8913 | 9437 | +5.9 % | 0.889 .. 1.125 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 192229 | 192929 | +0.4 % | 0.987 .. 1.008 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 15342 | 15339 | -0.0 % | 0.995 .. 1.002 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 25166 | 25166 | +0.0 % | 1.000 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 27002 | 26011 | -3.7 % | 0.923 .. 1.020 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15124 | 15266 | +0.9 % | 0.989 .. 1.060 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 35945 | 35835 | -0.3 % | 0.970 .. 1.011 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 341321 | 341670 | +0.1 % | 0.989 .. 1.004 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8061 | 8087 | +0.3 % | 0.993 .. 1.010 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 350603 | 350924 | +0.1 % | 0.869 .. 1.212 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 11410 | 11351 | -0.5 % | 0.989 .. 1.012 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 61657 | 59351 | -3.7 % | 0.857 .. 1.128 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 25500 | 26182 | +2.7 % | 0.919 .. 1.118 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 32506 | 33554 | +3.2 % | 0.109 .. 8.533 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 50014 | 50221 | +0.4 % | 0.993 .. 1.021 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 56782 | 56074 | -1.2 % | 0.972 .. 1.016 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1966 | 1966 | +0.0 % | 1.000 .. 1.067 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2359 | 2490 | +5.6 % | 0.900 .. 1.111 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.841 | 1.83 | -0.6 % | 0.960 .. 1.000 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1695330 | 1705966 | +0.6 % | 0.999 .. 1.021 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 490611 | 487036 | -0.7 % | 0.916 .. 1.031 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4217 | 4176 | -1.0 % | 0.986 .. 1.010 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 381942 | 384196 | +0.6 % | 0.980 .. 1.018 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7776 | 7772 | -0.1 % | 0.986 .. 1.013 | 6 % (measured spread) | within |
