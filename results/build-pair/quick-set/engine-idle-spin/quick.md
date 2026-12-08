# Quick set: A/B

A: mdp=96fa5f022583 bench=ff3c1fde5e30
B: mdp=96fa5f022583 bench=ff3c1fde5e30 config=engine_idle=spin

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 61.3, 61.3, 61.3 | AC on, profile performance, governor performance x4, load 2.28/2.67/3.37 | AC on, profile performance, governor performance x4, load 4.91/3.83/3.7 |

    run_benchmarks.sh quick build/sides/engine-after/mdp-bench/build/bench-release build/sides/engine-after-spin/bench-release --no-build --rounds 3 --only rr-1,rr-64,oneway-4k-consume,rr-1024-consume --out runs/quick-engine-idle-spin

## Worse beyond the threshold

* rr-64 messages_per_s: -7.9 % (threshold 6 %)
* rr-64 cpu_ns_per_unit: +56.4 % (threshold 7.4 %)
* rr-64 rtt_p99_us: +27.3 % (threshold 12.5 %)
* oneway-4k-consume messages_per_s: -54.9 % (threshold 45.4 %)
* oneway-4k-consume cpu_ns_per_unit: +182.1 % (threshold 11.7 %)
* rr-1024-consume messages_per_s: -11.6 % (threshold 10.9 %)
* rr-1024-consume cpu_ns_per_unit: +51.3 % (threshold 8.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 37690 | 38785 | +2.9 % | 0.999 .. 1.049 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 103824 | 107883 | +3.9 % | 1.024 .. 1.082 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 26.62 | 24.57 | -7.7 % | 0.857 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 40.96 | 36.86 | -10.0 % | 0.900 .. 0.900 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 155381 | 143138 | -7.9 % | 0.898 .. 1.026 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 19561 | 30596 | +56.4 % | 1.351 .. 1.595 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 917.5 | +27.3 % | 1.182 .. 1.273 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 852 | 983 | +15.4 % | 1.000 .. 1.231 | 29.7 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1315010 | 592735 | -54.9 % | 0.374 .. 0.459 | 45.4 % (measured spread) | worse, beyond 45.4 % |
| oneway-4k-consume | cpu_ns_per_unit | 2674 | 7542 | +182.1 % | 2.774 .. 3.337 | 11.7 % (measured spread) | worse, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 597163 | 527907 | -11.6 % | 0.869 .. 0.895 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 5407 | 8183 | +51.3 % | 1.483 .. 1.555 | 8.5 % (measured spread) | worse, beyond 8.5 % |
