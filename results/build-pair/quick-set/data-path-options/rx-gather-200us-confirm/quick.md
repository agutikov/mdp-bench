# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=200us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 29.6, 29.6, 29.5, 29.6, 29.6, 29.5 | AC on, profile performance, governor performance x4, load 4.38/4.15/4.04 | AC on, profile performance, governor performance x4, load 3.47/3.65/3.85 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-200us/bench-release --rounds 6 --out runs/options/rx-gather-200us-confirm --no-build --only rr-64,rr-1024-consume

## Worse beyond the threshold

* rr-64 rtt_p99_us: +18.2 % (threshold 12.5 %)
* rr-1024-consume messages_per_s: -12.8 % (threshold 10.9 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-64 | messages_per_s | 121225 | 113975 | -6.0 % | 0.931 .. 0.953 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14708 | 14346 | -2.5 % | 0.961 .. 0.990 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 852 | +18.2 % | 1.182 .. 1.182 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 917.5 | +16.7 % | 1.167 .. 1.167 | 29.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 490737 | 428118 | -12.8 % | 0.869 .. 0.877 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6505 | 6628 | +1.9 % | 1.015 .. 1.025 | 8.5 % (measured spread) | within |
