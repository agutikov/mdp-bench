# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false mdp_options=sender_window=ring

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 3.21/3.45/3.5 | AC on, profile performance, governor performance x4, load 2.56/3.24/3.43 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-ring/bench-release --rounds 3 --out runs/options/ring-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 591609 | 632556 | +6.9 % | 1.066 .. 1.074 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3533 | 3355 | -5.0 % | 0.944 .. 0.961 | 6 % (measured spread) | within |
