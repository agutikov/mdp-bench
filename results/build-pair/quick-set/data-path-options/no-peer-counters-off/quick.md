# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=peer_traffic_counters=false;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.2, 43.2, 43.3 | AC on, profile performance, governor performance x4, load 2.56/3.24/3.43 | AC on, profile performance, governor performance x4, load 3.12/3.23/3.4 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-no-peer-counters/bench-release --rounds 3 --out runs/options/no-peer-counters-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195152 | 195579 | +0.2 % | 0.997 .. 1.004 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15247 | 15173 | -0.5 % | 0.994 .. 0.998 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.985 .. 1.013 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 487268 | 492879 | +1.2 % | 0.926 .. 1.020 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4170 | 4143 | -0.7 % | 0.982 .. 1.011 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 375859 | 381093 | +1.4 % | 1.014 .. 1.024 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7905 | 7765 | -1.8 % | 0.979 .. 0.987 | 8.5 % (measured spread) | within |
