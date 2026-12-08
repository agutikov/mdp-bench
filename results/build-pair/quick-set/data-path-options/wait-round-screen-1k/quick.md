# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=gather_after_round

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 43, 42.9 | AC on, profile performance, governor performance x4, load 4.42/3.73/3.74 | AC on, profile performance, governor performance x4, load 3.57/3.82/3.79 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-round/bench-release --rounds 3 --out runs/options/wait-round-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 768835 | 798571 | +3.9 % | 1.036 .. 1.041 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3291 | 3125 | -5.0 % | 0.948 .. 0.950 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1089818 | 1152901 | +5.8 % | 1.054 .. 1.069 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2550 | 2394 | -6.1 % | 0.934 .. 0.948 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 497585 | 498730 | +0.2 % | 0.986 .. 1.002 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6475 | 6450 | -0.4 % | 0.995 .. 1.005 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3408 | +8.3 % | 1.000 .. 1.250 | 50 % (measured spread) | within |
