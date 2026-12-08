# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.8, 42.7, 42.8, 42.7, 42.8, 42.8 | AC on, profile performance, governor performance x4, load 0.44/0.85/1.79 | AC on, profile performance, governor performance x4, load 4.29/2.76/2.36 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/new/mdp-bench/build/bench-release --rounds 6 --out runs/options/self-1k-1 --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 755432 | 751548 | -0.5 % | 0.983 .. 1.001 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3327 | 3330 | +0.1 % | 0.996 .. 1.005 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1061441 | 1058117 | -0.3 % | 0.949 .. 1.005 | 6 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2598 | 2593 | -0.2 % | 0.993 .. 1.010 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 487919 | 485527 | -0.5 % | 0.993 .. 1.002 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6557 | 6578 | +0.3 % | 0.996 .. 1.010 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2884 | 2884 | +0.0 % | 1.000 .. 1.100 | 25.8 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3539 | 3670 | +3.7 % | 1.000 .. 1.077 | 42.2 % (measured spread) | within |
