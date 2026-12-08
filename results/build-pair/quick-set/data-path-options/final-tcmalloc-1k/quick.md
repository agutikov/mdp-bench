# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43, 43, 43, 43, 43, 43 | AC on, profile performance, governor performance x4, load 3.62/3.85/3.76 | AC on, profile performance, governor performance x4, load 3.59/3.73/3.73 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/final-tcmalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/final-tcmalloc-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 881769 | 983987 | +11.6 % | 1.105 .. 1.119 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3080 | 2723 | -11.6 % | 0.882 .. 0.890 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1202465 | 1351657 | +12.4 % | 1.103 .. 1.165 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2295 | 2013 | -12.3 % | 0.860 .. 0.891 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 540814 | 591898 | +9.4 % | 1.087 .. 1.100 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6086 | 5580 | -8.3 % | 0.914 .. 0.921 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2359 | -10.0 % | 0.900 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 2884 | -8.3 % | 0.846 .. 1.000 | 50 % (measured spread) | within |
