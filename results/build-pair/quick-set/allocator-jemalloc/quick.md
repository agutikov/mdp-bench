# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 213, 220.6, 208, 208, 210.4, 209.2 | AC on, profile performance, governor performance x8, load 0.33/2.91/4.29 | AC on, profile performance, governor performance x8, load 3.35/3.85/3.99 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/payload-jemalloc/bench-release --no-build --rounds 6 --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --target oneway-4k-consume:cpu_ns_per_unit --target rr-1024-consume:cpu_ns_per_unit --out runs/quick-alloc-jemalloc

## Keep rule

targets: oneway-4k-consume, rr-1024-consume; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **not kept**

* oneway-4k-consume cpu_ns_per_unit: -5.3 %, within
* rr-1024-consume cpu_ns_per_unit: -5.0 %, within

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28241 | 28581 | +1.2 % | 0.986 .. 1.028 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 61653 | 60775 | -1.4 % | 0.965 .. 1.006 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 40.96 | 43.01 | +5.0 % | 1.000 .. 1.182 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 123709 | 124349 | +0.5 % | 0.991 .. 1.016 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 16805 | 16414 | -2.3 % | 0.973 .. 0.983 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.083 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 950.3 | 950.3 | +0.0 % | 0.929 .. 1.500 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 183451 | 186130 | +1.5 % | 0.989 .. 1.029 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 16157 | 15944 | -1.3 % | 0.971 .. 0.993 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 8126 | 7864 | -3.2 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9376 | 9437 | +0.7 % | 1.000 .. 1.222 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 178956 | 182568 | +2.0 % | 1.008 .. 1.032 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 16456 | 16131 | -2.0 % | 0.978 .. 0.995 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 27263 | 25166 | -7.7 % | 0.923 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 29360 | 27263 | -7.1 % | 0.916 .. 1.000 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15249 | 15160 | -0.6 % | 0.970 .. 1.012 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 37861 | 37319 | -1.4 % | 0.961 .. 0.996 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 329094 | 341847 | +3.9 % | 1.026 .. 1.048 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8290 | 8140 | -1.8 % | 0.972 .. 0.993 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 330414 | 358136 | +8.4 % | 1.043 .. 1.241 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 12095 | 11552 | -4.5 % | 0.931 .. 0.984 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 56950 | 62755 | +10.2 % | 0.933 .. 1.450 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 26938 | 24905 | -7.5 % | 0.745 .. 1.062 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 17695 | -47.3 % | 0.102 .. 1.000 | 12.5 % (measured spread) | better, beyond 12.5 % |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 0.889 .. 6.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 50194 | 51115 | +1.8 % | 1.017 .. 1.033 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 56943 | 55134 | -3.2 % | 0.955 .. 0.973 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1966 | 1966 | +0.0 % | 0.937 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2621 | 2490 | -5.0 % | 0.900 .. 1.111 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.844 | 1.862 | +0.9 % | 1.007 .. 1.021 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1700014 | 1673210 | -1.6 % | 0.981 .. 0.991 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 372683 | 381373 | +2.3 % | 0.929 .. 1.048 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4883 | 4623 | -5.3 % | 0.932 .. 1.026 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 317578 | 335346 | +5.6 % | 1.030 .. 1.082 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 9346 | 8878 | -5.0 % | 0.939 .. 0.966 | 6 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| rr-16k | a | 4 | excluded: noisy_neighbour: other work used 30% of the run's CPUs before the start (limit 20%) |
