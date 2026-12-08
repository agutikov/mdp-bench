# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.9, 42.9, 42.9, 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 2.99/3.38/3.69 | AC on, profile performance, governor performance x4, load 4.36/3.95/3.85 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/tcmalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/tcmalloc-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 772411 | 880554 | +14.0 % | 1.134 .. 1.148 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3276 | 2881 | -12.0 % | 0.874 .. 0.882 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1090421 | 1276617 | +17.1 % | 1.164 .. 1.181 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2537 | 2158 | -14.9 % | 0.844 .. 0.862 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 499823 | 554136 | +10.9 % | 1.103 .. 1.113 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6443 | 5826 | -9.6 % | 0.903 .. 0.909 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.900 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3277 | 3146 | -4.0 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
