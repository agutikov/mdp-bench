# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=confirmation_repeat_delay=300ms

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 47.3, 47.3, 47.2 | AC on, profile performance, governor performance x4, load 3.61/3.6/3.63 | AC on, profile performance, governor performance x4, load 2.25/3.04/3.41 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/repeat-300ms/bench-release --rounds 3 --out runs/options/repeat-300ms-screen --no-build --only loss-1,rr-1024,oneway-4k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 203038 | 202217 | -0.4 % | 0.995 .. 1.002 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13682 | 13692 | +0.1 % | 1.000 .. 1.003 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8378 | -0.1 % | 0.937 .. 1.007 | 47.2 % (measured spread) | within |
| loss-1 | messages_per_s | 15008 | 14989 | -0.1 % | 0.990 .. 0.999 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 35120 | 36263 | +3.3 % | 1.003 .. 1.038 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 936735 | 939370 | +0.3 % | 0.999 .. 1.003 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2859 | 2868 | +0.3 % | 0.997 .. 1.010 | 11.7 % (measured spread) | within |
