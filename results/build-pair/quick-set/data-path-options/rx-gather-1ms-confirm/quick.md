# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=1000us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 42.3, 42.3, 42.3, 42.3, 42.3, 42.3 | AC on, profile performance, governor performance x4, load 3.03/3.28/3.64 | AC on, profile performance, governor performance x4, load 2.29/2.89/3.4 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-1ms/bench-release --rounds 6 --out runs/options/rx-gather-1ms-confirm --no-build --only rr-64,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-64 messages_per_s: -72.3 % (threshold 6 %)
* rr-64 cpu_ns_per_unit: +69.9 % (threshold 7.4 %)
* rr-64 rtt_p99_us: +336.4 % (threshold 12.5 %)
* rr-64 rtt_p999_us: +333.3 % (threshold 29.7 %)
* oneway-4k-consume messages_per_s: -60.2 % (threshold 45.4 %)
* rr-1024-consume messages_per_s: -56.1 % (threshold 10.9 %)
* rr-1024-consume cpu_ns_per_unit: +26.4 % (threshold 8.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-64 | messages_per_s | 122200 | 33867 | -72.3 % | 0.273 .. 0.282 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14609 | 24824 | +69.9 % | 1.628 .. 1.791 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 3146 | +336.4 % | 4.000 .. 4.364 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 3408 | +333.3 % | 4.000 .. 4.333 | 29.7 % (measured spread) | worse, beyond 29.7 % |
| oneway-4k-consume | messages_per_s | 940027 | 373835 | -60.2 % | 0.394 .. 0.400 | 45.4 % (measured spread) | worse, beyond 45.4 % |
| oneway-4k-consume | cpu_ns_per_unit | 2862 | 3196 | +11.7 % | 1.110 .. 1.135 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 492325 | 216300 | -56.1 % | 0.428 .. 0.445 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6477 | 8188 | +26.4 % | 1.257 .. 1.299 | 8.5 % (measured spread) | worse, beyond 8.5 % |
