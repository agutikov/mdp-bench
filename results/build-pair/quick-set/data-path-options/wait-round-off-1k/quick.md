# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=gather_after_round;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 4.84/3.69/3.48 | AC on, profile performance, governor performance x4, load 3.74/3.55/3.44 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-wait-round/bench-release --rounds 3 --out runs/options/wait-round-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 588786 | 579935 | -1.5 % | 0.979 .. 1.044 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3553 | 3347 | -5.8 % | 0.861 .. 0.942 | 6 % (measured spread) | within |
