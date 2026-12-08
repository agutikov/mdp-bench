# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 4.37/4.45/3.89 | AC on, profile performance, governor performance x4, load 4.6/4.52/3.99 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/tcmalloc/mdp-bench/build/bench-release --rounds 3 --out runs/options/tcmalloc-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 756520 | 864025 | +14.2 % | 1.133 .. 1.152 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3345 | 2918 | -12.8 % | 0.872 .. 0.881 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1066092 | 1249079 | +17.2 % | 1.164 .. 1.176 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2597 | 2209 | -14.9 % | 0.848 .. 0.858 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 488024 | 542755 | +11.2 % | 1.092 .. 1.113 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6577 | 5942 | -9.6 % | 0.902 .. 0.909 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2884 | 2621 | -9.1 % | 0.909 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3146 | -7.7 % | 0.800 .. 1.231 | 50 % (measured spread) | within |
