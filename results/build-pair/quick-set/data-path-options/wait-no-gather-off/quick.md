# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=no_gather;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.2, 43.3, 43.2 | AC on, profile performance, governor performance x4, load 1.32/2.49/3.27 | AC on, profile performance, governor performance x4, load 3.33/2.84/3.3 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-wait-no-gather/bench-release --rounds 3 --out runs/options/wait-no-gather-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-1024 messages_per_s: -10.5 % (threshold 6.5 %)
* rr-1024 cpu_ns_per_unit: +12.4 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195241 | 174763 | -10.5 % | 0.892 .. 0.897 | 6.5 % (measured spread) | worse, beyond 6.5 % |
| rr-1024 | cpu_ns_per_unit | 15221 | 17103 | +12.4 % | 1.121 .. 1.124 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024 | rtt_p99_us | 7864 | 9437 | +20.0 % | 1.200 .. 1.286 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 10486 | +11.1 % | 1.111 .. 1.250 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 446460 | 506271 | +13.4 % | 0.958 .. 1.151 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4219 | 4390 | +4.1 % | 1.033 .. 1.058 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 377039 | 367562 | -2.5 % | 0.974 .. 0.986 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7924 | 8280 | +4.5 % | 1.043 .. 1.051 | 8.5 % (measured spread) | within |
