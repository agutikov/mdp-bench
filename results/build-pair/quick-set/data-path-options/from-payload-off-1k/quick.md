# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_from_payload=true;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 13, 13, 13 | AC on, profile performance, governor performance x4, load 3.59/3.67/3.57 | AC on, profile performance, governor performance x4, load 2.98/3.49/3.52 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-from-payload/bench-release --rounds 3 --out runs/options/from-payload-off-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume | messages_per_s | 590187 | 605343 | +2.6 % | 0.919 .. 1.033 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3528 | 3566 | +1.1 % | 1.000 .. 1.154 | 6 % (measured spread) | within |
