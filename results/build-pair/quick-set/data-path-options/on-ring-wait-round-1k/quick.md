# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=send_wait=gather_after_round

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43, 43, 43, 43, 43, 43 | AC on, profile performance, governor performance x4, load 3.45/3.52/3.7 | AC on, profile performance, governor performance x4, load 3.81/3.67/3.72 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/on-ring-wait-round/bench-release --rounds 6 --out runs/options/on-ring-wait-round-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 880918 | 903587 | +2.6 % | 1.011 .. 1.037 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3087 | 2931 | -5.1 % | 0.945 .. 0.959 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1220158 | 1276709 | +4.6 % | 1.035 .. 1.066 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2247 | 2183 | -2.8 % | 0.961 .. 0.983 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 541247 | 542386 | +0.2 % | 0.995 .. 1.007 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6073 | 6071 | -0.0 % | 0.995 .. 1.003 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.900 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
