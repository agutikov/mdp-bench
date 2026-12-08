# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=gather_after_short_wait;send_wait_interval=50us;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 3.89/3.15/3.33 | AC on, profile performance, governor performance x4, load 2.92/2.99/3.26 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-wait-short/bench-release --rounds 3 --out runs/options/wait-short-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 589607 | 614604 | +4.2 % | 1.033 .. 1.054 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3531 | 3315 | -6.1 % | 0.937 .. 0.942 | 6 % (measured spread) | better, beyond 6 % |
