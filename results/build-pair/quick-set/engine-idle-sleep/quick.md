# Quick set: A/B

A: mdp=96fa5f022583 bench=ff3c1fde5e30
B: mdp=96fa5f022583 bench=ff3c1fde5e30 config=engine_idle=sleep

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 61.3, 61.3, 61.3 | AC on, profile performance, governor performance x4, load 1.08/2.52/3.49 | AC on, profile performance, governor performance x4, load 3.19/2.85/3.44 |

    run_benchmarks.sh quick build/sides/engine-after/mdp-bench/build/bench-release build/sides/engine-after-sleep/bench-release --no-build --rounds 3 --only rr-1,rr-64,oneway-4k-consume,rr-1024-consume --out runs/quick-engine-idle-sleep

## Worse beyond the threshold

* rr-1 messages_per_s: -27.2 % (threshold 17.3 %)
* rr-1 rtt_p99_us: +53.8 % (threshold 12.5 %)
* rr-1 rtt_p999_us: +60.0 % (threshold 42.9 %)
* rr-64 messages_per_s: -24.7 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 37548 | 27320 | -27.2 % | 0.692 .. 0.735 | 17.3 % (measured spread) | worse, beyond 17.3 % |
| rr-1 | cpu_ns_per_unit | 103486 | 48043 | -53.6 % | 0.458 .. 0.481 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1 | rtt_p99_us | 26.62 | 40.96 | +53.8 % | 1.429 .. 1.538 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-1 | rtt_p999_us | 40.96 | 65.53 | +60.0 % | 1.600 .. 1.667 | 42.9 % (measured spread) | worse, beyond 42.9 % |
| rr-64 | messages_per_s | 158118 | 119038 | -24.7 % | 0.751 .. 0.766 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 19457 | 12681 | -34.8 % | 0.650 .. 0.652 | 7.4 % (measured spread) | better, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 720.9 | +0.0 % | 0.909 .. 1.100 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 852 | 786.4 | -7.7 % | 0.923 .. 1.000 | 29.7 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1302045 | 1098194 | -15.7 % | 0.826 .. 0.853 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2694 | 2262 | -16.0 % | 0.834 .. 0.844 | 11.7 % (measured spread) | better, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 593069 | 644351 | +8.6 % | 1.073 .. 1.112 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 5408 | 4289 | -20.7 % | 0.785 .. 0.803 | 8.5 % (measured spread) | better, beyond 8.5 % |
