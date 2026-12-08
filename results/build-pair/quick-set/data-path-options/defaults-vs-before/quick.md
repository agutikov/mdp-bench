# Quick set: A/B

A: mdp=066f7a6539db bench=9fe28770a939
B: mdp=ac86b82c7210 bench=9fe28770a939

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 207.5, 207.8, 207.3, 207.6, 208.3, 208 | AC on, profile performance, governor performance x8, load 0.39/1.87/3.95 | AC on, profile performance, governor performance x8, load 3.16/3.17/3.52 |

    run_benchmarks.sh quick build/sides/before/mdp-bench/build/bench-release build/sides/closing/mdp-bench/build/bench-release --rounds 6 --out runs/options/closing-vs-before --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29237 | 29233 | -0.0 % | 0.994 .. 1.005 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 59770 | 59736 | -0.1 % | 0.994 .. 1.005 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.125 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 123245 | 123384 | +0.1 % | 0.988 .. 1.006 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14468 | 14218 | -1.7 % | 0.974 .. 1.002 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 720.9 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 203652 | 211956 | +4.1 % | 1.037 .. 1.048 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13549 | 13191 | -2.6 % | 0.971 .. 0.977 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6816 | -7.1 % | 0.929 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7864 | +0.0 % | 0.937 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 201129 | 209165 | +4.0 % | 1.037 .. 1.049 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13750 | 13374 | -2.7 % | 0.971 .. 0.979 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 1.000 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24440 | 23069 | -5.6 % | 0.917 .. 0.961 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15222 | 15235 | +0.1 % | 0.986 .. 1.042 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 34439 | 34118 | -0.9 % | 0.961 .. 1.046 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 349713 | 369932 | +5.8 % | 1.054 .. 1.060 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6726 | 6535 | -2.8 % | 0.971 .. 0.973 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 355959 | 359143 | +0.9 % | 0.851 .. 1.215 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10221 | 9754 | -4.6 % | 0.933 .. 0.970 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 66618 | 65698 | -1.4 % | 0.854 .. 1.154 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 23210 | 22949 | -1.1 % | 0.873 .. 1.120 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 31457 | 18743 | -40.4 % | 0.094 .. 10.667 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 54801 | 54611 | -0.3 % | 0.983 .. 1.029 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 49040 | 48464 | -1.2 % | 0.960 .. 1.022 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1704 | 1704 | +0.0 % | 1.000 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2097 | 2097 | +0.0 % | 1.000 .. 1.067 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.844 | 1.844 | -0.0 % | 0.997 .. 1.004 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1413435 | 1415966 | +0.2 % | 0.999 .. 1.004 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 952414 | 1050712 | +10.3 % | 1.092 .. 1.135 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2808 | 2650 | -5.6 % | 0.937 .. 0.950 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 496829 | 537420 | +8.2 % | 1.059 .. 1.107 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6427 | 6066 | -5.6 % | 0.929 .. 0.961 | 8.5 % (measured spread) | within |
