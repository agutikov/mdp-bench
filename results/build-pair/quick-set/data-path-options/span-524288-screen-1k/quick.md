# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=max_enqueued_packets=524288

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 4.39/4.49/4.35 | AC on, profile performance, governor performance x4, load 4.73/4.54/4.39 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/span-524288/bench-release --rounds 3 --out runs/options/span-524288-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 757988 | 761968 | +0.5 % | 1.005 .. 1.012 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3336 | 3311 | -0.7 % | 0.988 .. 0.997 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1059439 | 1059997 | +0.1 % | 0.988 .. 1.006 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2599 | 2599 | -0.0 % | 0.997 .. 1.009 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 488250 | 490495 | +0.5 % | 1.005 .. 1.008 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6567 | 6536 | -0.5 % | 0.995 .. 0.997 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2884 | 2884 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3408 | +0.0 % | 1.000 .. 1.077 | 50 % (measured spread) | within |
