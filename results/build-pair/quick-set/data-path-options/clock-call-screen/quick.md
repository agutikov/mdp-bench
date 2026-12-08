# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_clock=call

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 103.6, 103, 103.3 | AC on, profile performance, governor performance x8, load 3.51/3.65/3.64 | AC on, profile performance, governor performance x8, load 3.37/3.3/3.47 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/clock-call/bench-release --rounds 3 --out runs/options/clock-call-screen --no-build --only rr-1024,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 202438 | 201694 | -0.4 % | 0.991 .. 0.997 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13670 | 13622 | -0.4 % | 0.994 .. 0.997 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 8389 | +6.7 % | 1.000 .. 1.067 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 347378 | 347553 | +0.1 % | 0.995 .. 1.006 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6791 | 6775 | -0.2 % | 0.997 .. 1.003 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 342508 | 361665 | +5.6 % | 1.002 .. 1.084 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10665 | 9974 | -6.5 % | 0.929 .. 0.963 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 934868 | 934649 | -0.0 % | 0.989 .. 1.017 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2862 | 2821 | -1.4 % | 0.975 .. 0.987 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 493342 | 517440 | +4.9 % | 1.038 .. 1.057 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6466 | 6190 | -4.3 % | 0.951 .. 0.962 | 8.5 % (measured spread) | within |
