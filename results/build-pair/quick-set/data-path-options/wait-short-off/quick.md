# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=gather_after_short_wait;send_wait_interval=50us;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.3, 43.1, 43.3 | AC on, profile performance, governor performance x4, load 2.88/2.8/3.26 | AC on, profile performance, governor performance x4, load 3.89/3.15/3.33 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-wait-short/bench-release --rounds 3 --out runs/options/wait-short-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195653 | 198021 | +1.2 % | 1.008 .. 1.018 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15254 | 15125 | -0.8 % | 0.987 .. 0.993 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 0.933 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 8389 | -11.1 % | 0.889 .. 1.125 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 486223 | 469316 | -3.5 % | 0.953 .. 0.985 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4174 | 3990 | -4.4 % | 0.945 .. 0.961 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 376379 | 374748 | -0.4 % | 0.996 .. 0.997 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7937 | 7889 | -0.6 % | 0.993 .. 1.004 | 8.5 % (measured spread) | within |
