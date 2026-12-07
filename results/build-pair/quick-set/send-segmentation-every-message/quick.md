# Quick set: A/B

A: mdp=c0e21d622570 bench=d0026b9205fb
B: mdp=ae280aaf6f44 bench=d0026b9205fb

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 207.5, 220.8, 208.4, 220.3, 208.5, 208.7 | AC on, profile performance, governor performance x8, load 0.93/0.53/0.48 | AC on, profile performance, governor performance x8, load 4.25/3.77/2.92 |

    run_benchmarks.sh quick build/sides/s18-before/mdp-bench/build/bench-release build/sides/s18-gso/mdp-bench/build/bench-release --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --rounds 6 --out runs/s18-gso-ab

## Worse beyond the threshold

* mixed rtt_p999_us: +477.8 % (threshold 40 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28786 | 28688 | -0.3 % | 0.944 .. 1.005 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60382 | 60582 | +0.3 % | 0.989 .. 1.045 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 38.91 | 38.91 | +0.0 % | 0.900 .. 1.333 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 128755 | 122843 | -4.6 % | 0.940 .. 0.966 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 15846 | 14841 | -6.3 % | 0.928 .. 0.945 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 884.7 | 852 | -3.7 % | 0.625 .. 1.000 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 195532 | 201011 | +2.8 % | 1.009 .. 1.045 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15191 | 13989 | -7.9 % | 0.918 .. 0.936 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024 | rtt_p99_us | 7864 | 7340 | -6.7 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 8389 | -11.1 % | 0.889 .. 1.111 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 191581 | 198920 | +3.8 % | 1.029 .. 1.045 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 15397 | 14114 | -8.3 % | 0.913 .. 0.922 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | rtt_p99_us | 25166 | 23069 | -8.3 % | 0.917 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 27263 | 25166 | -7.7 % | 0.113 .. 0.980 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15243 | 15394 | +1.0 % | 0.993 .. 1.026 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 36128 | 35474 | -1.8 % | 0.962 .. 1.010 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 339642 | 346478 | +2.0 % | 1.011 .. 1.028 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8138 | 7043 | -13.5 % | 0.858 .. 0.872 | 6 % (measured spread) | better, beyond 6 % |
| peers-16 | messages_per_s | 343992 | 357073 | +3.8 % | 0.987 .. 1.148 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 11718 | 10450 | -10.8 % | 0.868 .. 0.927 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 55656 | 38976 | -30.0 % | 0.478 .. 1.500 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 27471 | 25119 | -8.6 % | 0.665 .. 1.005 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 37749 | +12.5 % | 0.078 .. 9.000 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 37749 | 218104 | +477.8 % | 1.000 .. 5.778 | 40 % (measured spread) | worse, beyond 40 % |
| rr-16k | messages_per_s | 50196 | 54210 | +8.0 % | 1.045 .. 1.108 | 6 % (measured spread) | better, beyond 6 % |
| rr-16k | cpu_ns_per_unit | 56519 | 50473 | -10.7 % | 0.871 .. 0.930 | 8.8 % (measured spread) | better, beyond 8.8 % |
| rr-16k | rtt_p99_us | 2097 | 1835 | -12.5 % | 0.875 .. 0.937 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2621 | 2490 | -5.0 % | 0.818 .. 1.182 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.835 | 1.849 | +0.8 % | 1.000 .. 1.021 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1710391 | 1464365 | -14.4 % | 0.845 .. 0.862 | 5 % (measured spread) | better, beyond 5 % |
| oneway-4k-consume | messages_per_s | 467588 | 820805 | +75.5 % | 1.713 .. 2.057 | 45.4 % (measured spread) | better, beyond 45.4 % |
| oneway-4k-consume | cpu_ns_per_unit | 4311 | 3034 | -29.6 % | 0.692 .. 0.709 | 11.7 % (measured spread) | better, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 377040 | 442938 | +17.5 % | 1.148 .. 1.199 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 7828 | 6662 | -14.9 % | 0.836 .. 0.868 | 8.5 % (measured spread) | better, beyond 8.5 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 3 | excluded: placement: Cpus_allowed_list differs from 0,2,4,6,8,10,12,14: {'req16': '16'} |
