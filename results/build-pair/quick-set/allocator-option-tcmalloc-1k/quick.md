# Quick set: A/B

A: mdp=7196924bec80 bench=ca274da8846f
B: mdp=7196924bec80 bench=ca274da8846f bench_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43, 43, 43.1, 43, 43.1, 43 | AC on, profile performance, governor performance x4, load 1.7/3.77/5.06 | AC on, profile performance, governor performance x4, load 4.67/4.22/4.92 |

    run_benchmarks.sh quick build/sides/p5prof-system/mdp-bench/build/bench-release build/sides/p5prof-tcmalloc/mdp-bench/build/bench-release --rounds 6 --out runs/allocator-option/tcmalloc-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 855416 | 967286 | +13.1 % | 1.114 .. 1.162 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3083 | 2734 | -11.3 % | 0.868 .. 0.893 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1157905 | 1320158 | +14.0 % | 1.094 .. 1.157 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2343 | 2024 | -13.6 % | 0.854 .. 0.882 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 530859 | 583711 | +10.0 % | 1.095 .. 1.171 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6139 | 5613 | -8.6 % | 0.902 .. 0.917 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2753 | 2490 | -9.5 % | 0.714 .. 0.909 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3146 | -7.7 % | 0.600 .. 1.000 | 50 % (measured spread) | within |
