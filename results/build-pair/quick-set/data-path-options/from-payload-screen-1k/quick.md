# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_from_payload=true

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 4.16/4.02/3.69 | AC on, profile performance, governor performance x4, load 3.4/3.77/3.64 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/from-payload/bench-release --rounds 3 --out runs/options/from-payload-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 773744 | 771450 | -0.3 % | 0.993 .. 1.012 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3288 | 3282 | -0.2 % | 0.992 .. 1.001 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1085018 | 1089111 | +0.4 % | 0.991 .. 1.007 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2535 | 2541 | +0.3 % | 0.994 .. 1.009 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 497721 | 500096 | +0.5 % | 1.003 .. 1.007 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6471 | 6441 | -0.5 % | 0.995 .. 0.996 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.083 | 50 % (measured spread) | within |
