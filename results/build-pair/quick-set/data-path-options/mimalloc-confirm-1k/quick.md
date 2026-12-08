# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=mimalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.9, 42.8, 42.9, 42.8, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 4.5/4.38/4.08 | AC on, profile performance, governor performance x4, load 4.38/4.15/4.04 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/mimalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/mimalloc-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 774142 | 864227 | +11.6 % | 1.111 .. 1.125 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3270 | 2916 | -10.8 % | 0.888 .. 0.894 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1084588 | 1240872 | +14.4 % | 1.138 .. 1.160 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2535 | 2227 | -12.2 % | 0.862 .. 0.885 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 499093 | 540277 | +8.3 % | 1.069 .. 1.087 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6453 | 5943 | -7.9 % | 0.917 .. 0.928 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.900 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3015 | -4.2 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
