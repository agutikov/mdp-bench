# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=peer_traffic_counters=false;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13.3, 13, 13 | AC on, profile performance, governor performance x4, load 3.12/3.23/3.4 | AC on, profile performance, governor performance x4, load 3.19/3.22/3.39 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-no-peer-counters/bench-release --rounds 3 --out runs/options/no-peer-counters-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 593460 | 604373 | +1.8 % | 1.004 .. 1.027 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3523 | 3463 | -1.7 % | 0.979 .. 0.983 | 6 % (measured spread) | within |
