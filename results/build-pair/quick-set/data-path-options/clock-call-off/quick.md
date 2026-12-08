# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_clock=call;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.2, 43.2, 43.2 | AC on, profile performance, governor performance x4, load 3.19/3.22/3.39 | AC on, profile performance, governor performance x4, load 4.33/3.74/3.56 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-clock-call/bench-release --rounds 3 --out runs/options/clock-call-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 194764 | 196129 | +0.7 % | 1.002 .. 1.008 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15261 | 15152 | -0.7 % | 0.990 .. 0.995 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7340 | -6.7 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 492576 | 481531 | -2.2 % | 0.917 .. 0.990 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4209 | 4079 | -3.1 % | 0.966 .. 1.000 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 372943 | 385315 | +3.3 % | 1.018 .. 1.037 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7936 | 7714 | -2.8 % | 0.969 .. 0.975 | 8.5 % (measured spread) | within |
