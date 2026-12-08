# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.3, 43.3, 43.5 | AC on, profile performance, governor performance x4, load 3.17/3.7/3.65 | AC on, profile performance, governor performance x4, load 3.21/3.55/3.6 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-tcmalloc/bench-release --rounds 3 --out runs/options/tcmalloc-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195666 | 205636 | +5.1 % | 1.044 .. 1.056 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15262 | 14667 | -3.9 % | 0.960 .. 0.967 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 6816 | -13.3 % | 0.867 .. 0.933 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 8389 | -11.1 % | 0.889 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 485546 | 512553 | +5.6 % | 0.969 .. 1.056 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4201 | 3904 | -7.1 % | 0.923 .. 0.946 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 376058 | 399847 | +6.3 % | 1.063 .. 1.067 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7929 | 7312 | -7.8 % | 0.917 .. 0.925 | 8.5 % (measured spread) | within |
