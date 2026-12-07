# Quick set: A/B

A: mdp=c0e21d622570 bench=d0026b9205fb
B: mdp=04382f4fd489 bench=8e4f9d8ed32d

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 207.9, 207.7, 208.6, 208, 208.9, 208.4 | AC on, profile performance, governor performance x8, load 3.81/2.98/1.98 | AC on, profile performance, governor performance x8, load 4.74/4.49/3.85 |

    run_benchmarks.sh quick build/sides/s18-before/mdp-bench/build/bench-release build/sides/s18-gso-final/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/s18-seg-ab --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28504 | 28309 | -0.7 % | 0.984 .. 1.061 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 61076 | 61131 | +0.1 % | 0.966 .. 1.007 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 40.96 | 43.01 | +5.0 % | 0.722 .. 1.111 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 0.889 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 126718 | 121232 | -4.3 % | 0.954 .. 0.969 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 16015 | 15028 | -6.2 % | 0.925 .. 0.946 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 0.923 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 983 | 1114 | +13.3 % | 0.923 .. 1.286 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 192549 | 199638 | +3.7 % | 1.027 .. 1.062 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15321 | 14073 | -8.1 % | 0.903 .. 0.922 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024 | rtt_p99_us | 7864 | 7602 | -3.3 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 8389 | -11.1 % | 0.800 .. 0.889 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 189436 | 196283 | +3.6 % | 1.031 .. 1.047 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 15541 | 14272 | -8.2 % | 0.915 .. 0.921 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | rtt_p99_us | 25166 | 25166 | +0.0 % | 0.995 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 27263 | 25950 | -4.8 % | 0.853 .. 1.000 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15400 | 15327 | -0.5 % | 0.966 .. 1.030 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 35679 | 34909 | -2.2 % | 0.958 .. 1.014 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 338771 | 343054 | +1.3 % | 1.009 .. 1.021 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8116 | 7051 | -13.1 % | 0.867 .. 0.870 | 6 % (measured spread) | better, beyond 6 % |
| peers-16 | messages_per_s | 356178 | 369084 | +3.6 % | 0.947 .. 1.084 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 11743 | 10663 | -9.2 % | 0.893 .. 0.919 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 59949 | 59601 | -0.6 % | 0.951 .. 1.045 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 25502 | 25184 | -1.2 % | 0.929 .. 1.024 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 32506 | 33554 | +3.2 % | 1.000 .. 1.333 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 34662 | 34679 | +0.0 % | 0.948 .. 1.055 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 49663 | 53480 | +7.7 % | 1.053 .. 1.084 | 6 % (measured spread) | better, beyond 6 % |
| rr-16k | cpu_ns_per_unit | 56590 | 50538 | -10.7 % | 0.876 .. 0.901 | 8.8 % (measured spread) | better, beyond 8.8 % |
| rr-16k | rtt_p99_us | 2097 | 1835 | -12.5 % | 0.875 .. 0.933 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2621 | 2359 | -10.0 % | 0.818 .. 1.000 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.82 | 1.849 | +1.6 % | 1.008 .. 1.031 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1709586 | 1464531 | -14.3 % | 0.849 .. 0.860 | 5 % (measured spread) | better, beyond 5 % |
| oneway-4k-consume | messages_per_s | 478191 | 810934 | +69.6 % | 1.679 .. 1.824 | 45.4 % (measured spread) | better, beyond 45.4 % |
| oneway-4k-consume | cpu_ns_per_unit | 4262 | 3017 | -29.2 % | 0.699 .. 0.725 | 11.7 % (measured spread) | better, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 370904 | 434311 | +17.1 % | 1.160 .. 1.180 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 7957 | 6756 | -15.1 % | 0.843 .. 0.856 | 8.5 % (measured spread) | better, beyond 8.5 % |
