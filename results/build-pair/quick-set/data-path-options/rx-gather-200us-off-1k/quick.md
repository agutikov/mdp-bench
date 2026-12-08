# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=200us;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13.1, 13, 13.1 | AC on, profile performance, governor performance x4, load 4.7/3.9/3.63 | AC on, profile performance, governor performance x4, load 4.04/3.83/3.62 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-rx-gather-200us/bench-release --rounds 3 --out runs/options/rx-gather-200us-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 592742 | 692739 | +16.9 % | 1.169 .. 1.208 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 3560 | 3251 | -8.7 % | 0.878 .. 0.920 | 6 % (measured spread) | better, beyond 6 % |
