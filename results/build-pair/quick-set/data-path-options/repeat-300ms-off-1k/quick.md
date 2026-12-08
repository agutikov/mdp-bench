# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=confirmation_repeat_delay=300ms;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 3.67/3.77/3.63 | AC on, profile performance, governor performance x4, load 3.11/3.63/3.59 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-repeat-300ms/bench-release --rounds 3 --out runs/options/repeat-300ms-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 589059 | 596549 | +1.3 % | 1.004 .. 1.014 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3538 | 3550 | +0.3 % | 1.003 .. 1.010 | 6 % (measured spread) | within |
