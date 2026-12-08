# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=no_gather

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 63.5, 63.5, 63.6, 63.5, 63.5, 63.5 | AC on, profile performance, governor performance x4, load 2.95/2.88/3.26 | AC on, profile performance, governor performance x4, load 3.68/3.83/3.61 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-no-gather/bench-release --rounds 6 --out runs/options/wait-no-gather-confirm --no-build --only rr-1024,rr-4096,oneway-4k,rr-1024-consume

## Worse beyond the threshold

* rr-1024 messages_per_s: -13.6 % (threshold 6.5 %)
* rr-1024 cpu_ns_per_unit: +22.5 % (threshold 6 %)
* rr-4096 messages_per_s: -13.4 % (threshold 6 %)
* rr-4096 cpu_ns_per_unit: +23.0 % (threshold 6 %)
* oneway-4k messages_per_s: -10.0 % (threshold 6 %)
* oneway-4k cpu_ns_per_unit: +21.1 % (threshold 6 %)
* rr-1024-consume messages_per_s: -12.1 % (threshold 10.9 %)
* rr-1024-consume cpu_ns_per_unit: +18.2 % (threshold 8.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 203155 | 175502 | -13.6 % | 0.861 .. 0.867 | 6.5 % (measured spread) | worse, beyond 6.5 % |
| rr-1024 | cpu_ns_per_unit | 13677 | 16756 | +22.5 % | 1.222 .. 1.227 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024 | rtt_p99_us | 7340 | 9437 | +28.6 % | 1.286 .. 1.385 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 9437 | +20.0 % | 1.125 .. 1.200 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 199605 | 172783 | -13.4 % | 0.850 .. 0.869 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 13855 | 17043 | +23.0 % | 1.221 .. 1.238 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | rtt_p99_us | 23069 | 27263 | +18.2 % | 1.182 .. 1.273 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24843 | 29360 | +18.2 % | 1.134 .. 1.224 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 347826 | 313076 | -10.0 % | 0.891 .. 0.905 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 6788 | 8221 | +21.1 % | 1.177 .. 1.245 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024-consume | messages_per_s | 494414 | 434569 | -12.1 % | 0.867 .. 0.895 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6459 | 7635 | +18.2 % | 1.162 .. 1.195 | 8.5 % (measured spread) | worse, beyond 8.5 % |
