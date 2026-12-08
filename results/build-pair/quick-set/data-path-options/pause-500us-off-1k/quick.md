# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=500us;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 4.12/3.87/3.61 | AC on, profile performance, governor performance x4, load 3.26/3.66/3.56 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-pause-500us/bench-release --rounds 3 --out runs/options/pause-500us-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 591206 | 603893 | +2.1 % | 1.011 .. 1.030 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3533 | 3554 | +0.6 % | 1.005 .. 1.009 | 6 % (measured spread) | within |
