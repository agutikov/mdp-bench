# Quick set: A/B

A: mdp=aea5661c966d bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.9, 60.1, 59.6, 59.8, 59.8, 59.8 | AC on, profile performance, governor performance x4, load 0.62/2.7/4.04 | AC on, profile performance, governor performance x4, load 3.98/3.71/4.06 |

    run_benchmarks.sh quick build/sides/window-after/mdp-bench/build/bench-release build/sides/s17-a-span/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-a-span

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 196530 | 196000 | -0.3 % | 0.993 .. 1.002 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15127 | 15126 | -0.0 % | 0.999 .. 1.004 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7602 | 7864 | +3.4 % | 1.000 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9207 | 9437 | +2.5 % | 1.000 .. 1.125 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 332926 | 343700 | +3.2 % | 1.023 .. 1.048 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8078 | 7974 | -1.3 % | 0.980 .. 0.994 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 368627 | 480596 | +30.4 % | 1.286 .. 1.360 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4481 | 4162 | -7.1 % | 0.906 .. 0.945 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | messages_per_s | 358892 | 382297 | +6.5 % | 1.013 .. 1.083 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 7786 | 7792 | +0.1 % | 0.993 .. 1.006 | 6 % (measured spread) | within |
