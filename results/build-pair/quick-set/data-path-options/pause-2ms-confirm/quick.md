# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=2ms

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 29.5, 29.5, 29.5, 29.5, 29.5, 29.5 | AC on, profile performance, governor performance x4, load 4.06/4.18/4.02 | AC on, profile performance, governor performance x4, load 2.02/3.28/3.7 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-2ms/bench-release --rounds 6 --out runs/options/pause-2ms-confirm --no-build --only rr-64,rr-1024-consume

## Worse beyond the threshold

* rr-64 messages_per_s: -82.9 % (threshold 6 %)
* rr-64 cpu_ns_per_unit: +68.8 % (threshold 7.4 %)
* rr-64 rtt_p99_us: +627.3 % (threshold 12.5 %)
* rr-64 rtt_p999_us: +566.7 % (threshold 29.7 %)
* rr-1024-consume messages_per_s: -42.4 % (threshold 10.9 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-64 | messages_per_s | 121758 | 20812 | -82.9 % | 0.169 .. 0.174 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14659 | 24747 | +68.8 % | 1.637 .. 1.709 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 5243 | +627.3 % | 7.249 .. 7.273 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 5243 | +566.7 % | 6.645 .. 7.242 | 29.7 % (measured spread) | worse, beyond 29.7 % |
| rr-1024-consume | messages_per_s | 494623 | 285079 | -42.4 % | 0.548 .. 0.594 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6466 | 6502 | +0.6 % | 0.994 .. 1.020 | 8.5 % (measured spread) | within |
