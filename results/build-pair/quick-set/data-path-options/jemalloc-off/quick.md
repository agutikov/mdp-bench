# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false mdp_options=allocator=jemalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.3, 43.2, 43.4 | AC on, profile performance, governor performance x4, load 3.11/3.63/3.59 | AC on, profile performance, governor performance x4, load 3.69/3.84/3.69 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-jemalloc/bench-release --rounds 3 --out runs/options/jemalloc-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195978 | 195226 | -0.4 % | 0.990 .. 0.999 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15242 | 15281 | +0.3 % | 1.003 .. 1.004 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7340 | -6.7 % | 0.933 .. 0.933 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 1.000 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 484383 | 529705 | +9.4 % | 1.004 .. 1.173 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4230 | 4287 | +1.3 % | 1.008 .. 1.014 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 374748 | 378919 | +1.1 % | 1.003 .. 1.024 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7893 | 7858 | -0.4 % | 0.988 .. 1.003 | 8.5 % (measured spread) | within |
