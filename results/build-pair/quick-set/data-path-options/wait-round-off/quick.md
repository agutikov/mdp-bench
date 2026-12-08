# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=gather_after_round;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.5, 43.1, 43.1 | AC on, profile performance, governor performance x4, load 2.92/2.99/3.26 | AC on, profile performance, governor performance x4, load 4.84/3.69/3.48 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-wait-round/bench-release --rounds 3 --out runs/options/wait-round-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195712 | 197124 | +0.7 % | 1.007 .. 1.009 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15255 | 15139 | -0.8 % | 0.991 .. 0.994 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7340 | -6.7 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 488444 | 468125 | -4.2 % | 0.955 .. 0.992 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4169 | 4003 | -4.0 % | 0.942 .. 0.969 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 373520 | 377071 | +1.0 % | 1.005 .. 1.010 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7938 | 7884 | -0.7 % | 0.989 .. 0.997 | 8.5 % (measured spread) | within |
