# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=max_enqueued_packets=262144

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.8, 42.8, 42.9 | AC on, profile performance, governor performance x4, load 4.83/4.96/4.45 | AC on, profile performance, governor performance x4, load 4.03/4.54/4.36 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/span-262144/bench-release --rounds 3 --out runs/options/span-262144-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 755378 | 758292 | +0.4 % | 1.000 .. 1.007 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3332 | 3317 | -0.5 % | 0.993 .. 0.995 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1060218 | 1059212 | -0.1 % | 0.991 .. 1.002 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2601 | 2595 | -0.2 % | 0.993 .. 1.008 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 487109 | 490386 | +0.7 % | 0.995 .. 1.009 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6575 | 6548 | -0.4 % | 0.993 .. 1.002 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2884 | 2884 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3408 | +0.0 % | 1.000 .. 1.071 | 50 % (measured spread) | within |
