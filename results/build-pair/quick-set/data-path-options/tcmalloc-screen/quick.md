# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 105.2, 105.5, 105 | AC on, profile performance, governor performance x8, load 4.92/3.7/3.47 | AC on, profile performance, governor performance x8, load 4.37/4.45/3.89 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/tcmalloc/mdp-bench/build/bench-release --rounds 3 --out runs/options/tcmalloc-screen --no-build --only rr-1024,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 200107 | 208893 | +4.4 % | 1.039 .. 1.046 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13869 | 13300 | -4.1 % | 0.959 .. 0.967 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6816 | -7.1 % | 0.867 .. 0.929 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 7864 | -6.3 % | 0.937 .. 0.937 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 343318 | 366227 | +6.7 % | 1.063 .. 1.068 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 6877 | 6610 | -3.9 % | 0.960 .. 0.963 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 378967 | 379529 | +0.1 % | 0.898 .. 1.164 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10611 | 10358 | -2.4 % | 0.920 .. 1.048 | 17.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.833 | 1.84 | +0.4 % | 1.002 .. 1.013 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1432883 | 1424740 | -0.6 % | 0.991 .. 0.998 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 924727 | 1022055 | +10.5 % | 1.097 .. 1.119 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2923 | 2668 | -8.7 % | 0.913 .. 0.916 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 478121 | 540280 | +13.0 % | 1.118 .. 1.142 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6623 | 5961 | -10.0 % | 0.886 .. 0.903 | 8.5 % (measured spread) | better, beyond 8.5 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 1 | excluded: placement: Cpus_allowed_list differs from 0,2,4,6,8,10,12,14: {'req16': '16'} |
