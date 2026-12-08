# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=payload_pool_bytes=268435456;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.5, 43.1, 43.1 | AC on, profile performance, governor performance x4, load 3.31/3.51/3.57 | AC on, profile performance, governor performance x4, load 3.59/3.63/3.62 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-pool-256m/bench-release --rounds 3 --out runs/options/pool-256m-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195603 | 199000 | +1.7 % | 1.016 .. 1.018 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15230 | 15069 | -1.1 % | 0.983 .. 0.992 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7340 | -6.7 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 8389 | -11.1 % | 0.889 .. 1.125 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 484933 | 479012 | -1.2 % | 0.979 .. 0.997 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4198 | 3989 | -5.0 % | 0.942 .. 0.965 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 374425 | 385231 | +2.9 % | 1.021 .. 1.036 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7918 | 7720 | -2.5 % | 0.970 .. 0.979 | 8.5 % (measured spread) | within |
