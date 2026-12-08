# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=500us;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.2, 43.1, 43.2 | AC on, profile performance, governor performance x4, load 3.9/3.76/3.55 | AC on, profile performance, governor performance x4, load 4.12/3.87/3.61 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-pause-500us/bench-release --rounds 3 --out runs/options/pause-500us-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195618 | 200402 | +2.4 % | 1.016 .. 1.028 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15233 | 14929 | -2.0 % | 0.979 .. 0.983 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6816 | -7.1 % | 0.929 .. 0.929 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 0.833 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 486034 | 493252 | +1.5 % | 0.998 .. 1.018 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4205 | 4225 | +0.5 % | 0.994 .. 1.014 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 376134 | 359928 | -4.3 % | 0.950 .. 0.964 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7910 | 7833 | -1.0 % | 0.987 .. 0.995 | 8.5 % (measured spread) | within |
