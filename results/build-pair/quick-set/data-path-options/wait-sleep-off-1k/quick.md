# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=fixed_sleep;send_wait_pause=20us;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13.1, 13.1, 13.1 | AC on, profile performance, governor performance x4, load 4.34/3.81/3.56 | AC on, profile performance, governor performance x4, load 3.9/3.76/3.55 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-wait-sleep/bench-release --rounds 3 --out runs/options/wait-sleep-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 591765 | 694375 | +17.3 % | 1.173 .. 1.176 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 3535 | 3416 | -3.4 % | 0.964 .. 0.969 | 6 % (measured spread) | within |
