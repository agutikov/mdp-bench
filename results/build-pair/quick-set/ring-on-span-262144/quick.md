# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.8, 59.7, 59.9, 59.7, 59.9, 59.8 | AC on, profile performance, governor performance x4, load 4.32/3.95/3.94 | AC on, profile performance, governor performance x4, load 3.65/4/4.02 |

    run_benchmarks.sh quick build/sides/s17-b-span/bench-release build/sides/s17-a-span/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-ring-on-span

## Worse beyond the threshold

* oneway-4k-consume messages_per_s: -12.6 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 184532 | 195593 | +6.0 % | 1.057 .. 1.065 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15956 | 15119 | -5.2 % | 0.946 .. 0.949 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.875 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.015 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 328232 | 343177 | +4.6 % | 1.034 .. 1.055 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8299 | 8009 | -3.5 % | 0.959 .. 0.971 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 547732 | 478822 | -12.6 % | 0.857 .. 0.901 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4809 | 4211 | -12.4 % | 0.843 .. 0.881 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | messages_per_s | 323333 | 382110 | +18.2 % | 1.171 .. 1.190 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 9194 | 7791 | -15.3 % | 0.843 .. 0.854 | 6 % (measured spread) | better, beyond 6 % |
