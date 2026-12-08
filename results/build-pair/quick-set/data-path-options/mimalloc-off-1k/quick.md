# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false mdp_options=allocator=mimalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13.1, 13, 13 | AC on, profile performance, governor performance x4, load 3.68/3.57/3.59 | AC on, profile performance, governor performance x4, load 3.51/3.55/3.59 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-mimalloc/bench-release --rounds 3 --out runs/options/mimalloc-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 591121 | 606930 | +2.7 % | 1.027 .. 1.035 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3543 | 3194 | -9.8 % | 0.899 .. 0.904 | 6 % (measured spread) | better, beyond 6 % |
