# Quick set: A/B

A: mdp=f28d358c7fb8 bench=64f04356213b
B: mdp=79ab59a56463 bench=dd9c3c8f8bcf

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 12 | 16.7, 16.7, 16.7, 16.7, 16.8, 16.8, 16.7, 16.7, 16.7, 16.7, 16.7, 16.8 | AC on, profile performance, governor performance x4, load 11.54/10.62/7.42 | AC on, profile performance, governor performance x4, load 4.92/7.56/6.81 |

    run_benchmarks.sh quick build/sides/before-layout3/mdp-bench/build/bench-release build/sides/after/mdp-bench/build/bench-release --no-build --rounds 12 --only rr-64 --out runs/quick-batch-rr64

## Worse beyond the threshold

* rr-64 messages_per_s: -35.4 % (threshold 6 %)
* rr-64 cpu_ns_per_unit: +16.9 % (threshold 7.4 %)
* rr-64 rtt_p99_us: +20.0 % (threshold 12.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-64 | messages_per_s | 188991 | 122029 | -35.4 % | 0.638 .. 0.666 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 18164 | 21230 | +16.9 % | 1.156 .. 1.182 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 655.4 | 786.4 | +20.0 % | 1.200 .. 1.200 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 917.5 | +16.7 % | 1.083 .. 1.167 | 29.7 % (measured spread) | within |
