# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=confirmation_repeat_delay=300ms;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.1, 43.2, 43.3 | AC on, profile performance, governor performance x4, load 4.04/3.83/3.62 | AC on, profile performance, governor performance x4, load 3.67/3.77/3.63 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-repeat-300ms/bench-release --rounds 3 --out runs/options/repeat-300ms-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195448 | 195574 | +0.1 % | 0.994 .. 1.005 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15239 | 15249 | +0.1 % | 0.998 .. 1.004 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 1.000 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 484628 | 485885 | +0.3 % | 1.000 .. 1.008 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4196 | 4139 | -1.4 % | 0.982 .. 0.999 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 372637 | 373983 | +0.4 % | 0.985 .. 1.014 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7935 | 7923 | -0.2 % | 0.989 .. 1.008 | 8.5 % (measured spread) | within |
