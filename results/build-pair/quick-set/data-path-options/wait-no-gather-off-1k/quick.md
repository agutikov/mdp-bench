# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=no_gather;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 3.33/2.84/3.3 | AC on, profile performance, governor performance x4, load 2.88/2.8/3.26 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-wait-no-gather/bench-release --rounds 3 --out runs/options/wait-no-gather-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 588687 | 604341 | +2.7 % | 1.009 .. 1.029 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3521 | 3682 | +4.6 % | 1.037 .. 1.049 | 6 % (measured spread) | within |
