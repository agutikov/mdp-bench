# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=gather_after_round

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 142.8, 143.2, 143.1 | AC on, profile performance, governor performance x8, load 4.46/4.18/3.93 | AC on, profile performance, governor performance x8, load 4.42/3.73/3.74 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-round/bench-release --rounds 3 --out runs/options/wait-round-screen --no-build --only rr-1,rr-64,rr-1024,rr-4096,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-1 messages_per_s: -86.4 % (threshold 17.3 %)
* rr-1 rtt_p99_us: +700.0 % (threshold 12.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28962 | 3940 | -86.4 % | 0.136 .. 0.137 | 17.3 % (measured spread) | worse, beyond 17.3 % |
| rr-1 | cpu_ns_per_unit | 60334 | 61658 | +2.2 % | 1.021 .. 1.022 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 294.9 | +700.0 % | 8.000 .. 8.000 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-1 | rtt_p999_us | 262.1 | 327.7 | +25.0 % | 1.250 .. 1.250 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 122343 | 125667 | +2.7 % | 1.015 .. 1.031 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14674 | 13641 | -7.0 % | 0.928 .. 0.949 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 720.9 | +0.0 % | 0.909 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 786.4 | 720.9 | -8.3 % | 0.917 .. 1.000 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 201473 | 202649 | +0.6 % | 1.000 .. 1.007 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13719 | 13598 | -0.9 % | 0.990 .. 0.992 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 1.000 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 199607 | 200000 | +0.2 % | 1.000 .. 1.003 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13875 | 13737 | -1.0 % | 0.989 .. 0.991 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 1.000 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24486 | 25166 | +2.8 % | 1.010 .. 1.031 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 346798 | 347211 | +0.1 % | 0.997 .. 1.004 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6808 | 6802 | -0.1 % | 0.998 .. 1.009 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 373719 | 357712 | -4.3 % | 0.930 .. 1.081 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10289 | 9859 | -4.2 % | 0.938 .. 0.964 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 933558 | 975152 | +4.5 % | 1.032 .. 1.048 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2868 | 2823 | -1.6 % | 0.977 .. 0.995 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 486887 | 488748 | +0.4 % | 0.994 .. 1.004 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6522 | 6521 | -0.0 % | 0.993 .. 1.004 | 8.5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | a | 1 | excluded: verdict_failed: bounded_memory |
