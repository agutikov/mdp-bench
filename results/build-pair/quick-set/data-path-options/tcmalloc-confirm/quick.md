# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 105.3, 104.9, 117.7, 105.7, 104.9, 105.4 | AC on, profile performance, governor performance x8, load 3.96/3.73/3.91 | AC on, profile performance, governor performance x8, load 2.99/3.38/3.69 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/tcmalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/tcmalloc-confirm --no-build --only rr-1024,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 202304 | 211821 | +4.7 % | 1.043 .. 1.050 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13691 | 13081 | -4.5 % | 0.953 .. 0.959 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6816 | -7.1 % | 0.857 .. 0.929 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8126 | 7864 | -3.2 % | 0.937 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 347250 | 372609 | +7.3 % | 1.069 .. 1.078 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 6799 | 6518 | -4.1 % | 0.955 .. 0.961 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 363164 | 358555 | -1.3 % | 0.852 .. 1.102 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10266 | 9760 | -4.9 % | 0.939 .. 0.992 | 17.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.845 | 1.847 | +0.1 % | 0.997 .. 1.009 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1416412 | 1414693 | -0.1 % | 0.993 .. 1.001 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 939037 | 1039567 | +10.7 % | 1.099 .. 1.132 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2860 | 2602 | -9.0 % | 0.899 .. 0.916 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 495994 | 565736 | +14.1 % | 1.119 .. 1.156 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6439 | 5736 | -10.9 % | 0.878 .. 0.907 | 8.5 % (measured spread) | better, beyond 8.5 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | a | 1 | excluded: placement: Cpus_allowed_list differs from 0,2,4,6,8,10,12,14: {'req16': '16'} |
| peers-16 | b | 3 | excluded: verdict_failed: bounded_memory |
