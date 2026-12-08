# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=fixed_sleep;send_wait_pause=20us;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.1, 43.1, 43 | AC on, profile performance, governor performance x4, load 3.52/3.5/3.43 | AC on, profile performance, governor performance x4, load 4.34/3.81/3.56 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-wait-sleep/bench-release --rounds 3 --out runs/options/wait-sleep-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195654 | 190430 | -2.7 % | 0.971 .. 0.984 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15261 | 15839 | +3.8 % | 1.036 .. 1.040 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 1.000 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.250 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 448175 | 538116 | +20.1 % | 1.134 .. 1.210 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4223 | 4610 | +9.2 % | 1.085 .. 1.135 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 374324 | 376318 | +0.5 % | 1.001 .. 1.013 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7926 | 8095 | +2.1 % | 1.019 .. 1.027 | 8.5 % (measured spread) | within |
