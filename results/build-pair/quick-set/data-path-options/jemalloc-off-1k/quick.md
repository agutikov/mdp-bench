# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false mdp_options=allocator=jemalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 3.69/3.84/3.69 | AC on, profile performance, governor performance x4, load 3.17/3.7/3.65 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-jemalloc/bench-release --rounds 3 --out runs/options/jemalloc-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 593521 | 618639 | +4.2 % | 1.040 .. 1.061 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3529 | 3190 | -9.6 % | 0.897 .. 0.906 | 6 % (measured spread) | better, beyond 6 % |
