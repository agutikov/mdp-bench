# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_clock=call;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 4.33/3.74/3.56 | AC on, profile performance, governor performance x4, load 3.2/3.53/3.5 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-clock-call/bench-release --rounds 3 --out runs/options/clock-call-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 592841 | 593511 | +0.1 % | 0.998 .. 1.011 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3549 | 3444 | -3.0 % | 0.959 .. 0.976 | 6 % (measured spread) | within |
