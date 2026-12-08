# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=mimalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 105.2, 105.3, 112, 105.2, 104.7, 104.3 | AC on, profile performance, governor performance x8, load 4.36/3.95/3.85 | AC on, profile performance, governor performance x8, load 4.5/4.38/4.08 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/mimalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/mimalloc-confirm --no-build --only rr-1024,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 202661 | 205586 | +1.4 % | 1.010 .. 1.018 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13676 | 13470 | -1.5 % | 0.981 .. 0.990 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6816 | -7.1 % | 0.929 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 7864 | -6.3 % | 0.937 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 348001 | 364425 | +4.7 % | 1.044 .. 1.053 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6796 | 6599 | -2.9 % | 0.968 .. 0.973 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 352113 | 353755 | +0.5 % | 0.985 .. 1.326 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10339 | 9740 | -5.8 % | 0.714 .. 1.014 | 17.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.846 | 1.855 | +0.5 % | 1.000 .. 1.008 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1416849 | 1409940 | -0.5 % | 0.993 .. 0.998 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 937772 | 956148 | +2.0 % | 1.006 .. 1.034 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2860 | 2738 | -4.3 % | 0.942 .. 0.966 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 492892 | 531409 | +7.8 % | 1.053 .. 1.094 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6474 | 6101 | -5.8 % | 0.931 .. 0.956 | 8.5 % (measured spread) | within |
