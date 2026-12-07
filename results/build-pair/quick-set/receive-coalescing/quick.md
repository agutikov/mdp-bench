# Quick set: A/B

A: mdp=04382f4fd489 bench=8e4f9d8ed32d
B: mdp=e05920a06da3 bench=8e4f9d8ed32d

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 210.9, 207.7, 207.4, 208.7, 219.9, 220.2 | AC on, profile performance, governor performance x8, load 4.74/4.49/3.85 | AC on, profile performance, governor performance x8, load 3.92/4.17/4.07 |

    run_benchmarks.sh quick build/sides/s18-gso-final/mdp-bench/build/bench-release build/sides/s18-gro/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/s18-gro-ab --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28425 | 28464 | +0.1 % | 0.992 .. 1.004 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 61164 | 61105 | -0.1 % | 0.990 .. 1.002 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 40.96 | 40.96 | +0.0 % | 0.900 .. 1.091 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 121623 | 122269 | +0.5 % | 0.981 .. 1.010 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 15014 | 14685 | -2.2 % | 0.972 .. 1.003 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 1180 | 1245 | +5.6 % | 1.000 .. 1.333 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 199808 | 201148 | +0.7 % | 0.998 .. 1.017 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 14073 | 13772 | -2.1 % | 0.976 .. 0.980 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7602 | 7340 | -3.4 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 0.833 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 197695 | 198871 | +0.6 % | 1.004 .. 1.009 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 14247 | 13915 | -2.3 % | 0.976 .. 0.977 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 25166 | 24117 | -4.2 % | 0.917 .. 1.091 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 27039 | 25166 | -6.9 % | 0.915 .. 1.083 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15520 | 15228 | -1.9 % | 0.957 .. 1.016 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 35195 | 35689 | +1.4 % | 0.986 .. 1.017 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 344608 | 343025 | -0.5 % | 0.992 .. 1.005 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 7061 | 6824 | -3.4 % | 0.962 .. 0.969 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 352666 | 349440 | -0.9 % | 0.845 .. 1.007 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10762 | 10550 | -2.0 % | 0.966 .. 1.019 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 64413 | 70494 | +9.4 % | 0.886 .. 1.195 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 23732 | 22063 | -7.0 % | 0.868 .. 1.074 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 30409 | 3408 | -88.8 % | 0.102 .. 1.067 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 0.889 .. 1.125 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 53662 | 53852 | +0.4 % | 0.984 .. 1.016 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 50401 | 49313 | -2.2 % | 0.956 .. 0.983 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1835 | 1835 | +0.0 % | 0.929 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2359 | 2359 | +0.0 % | 0.818 .. 1.222 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.85 | 1.838 | -0.6 % | 0.987 .. 1.000 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1463357 | 1426498 | -2.5 % | 0.970 .. 0.980 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 808264 | 914084 | +13.1 % | 1.119 .. 1.149 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 3032 | 2923 | -3.6 % | 0.955 .. 0.979 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 434995 | 484749 | +11.4 % | 1.089 .. 1.133 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6779 | 6563 | -3.2 % | 0.958 .. 0.990 | 8.5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 2 | excluded: verdict_failed: bounded_memory |
| peers-16 | b | 4 | excluded: verdict_failed: bounded_memory |
