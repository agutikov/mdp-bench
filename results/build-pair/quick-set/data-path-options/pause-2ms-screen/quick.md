# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=2ms

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 142, 143, 143.4 | AC on, profile performance, governor performance x8, load 3.1/3.59/3.61 | AC on, profile performance, governor performance x8, load 4.45/3.45/3.45 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-2ms/bench-release --rounds 3 --out runs/options/pause-2ms-screen --no-build --only rr-1,rr-64,rr-1024,rr-4096,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-1 rtt_p999_us: +772.3 % (threshold 42.9 %)
* rr-64 messages_per_s: -83.1 % (threshold 6 %)
* rr-64 cpu_ns_per_unit: +75.5 % (threshold 7.4 %)
* rr-64 rtt_p99_us: +627.3 % (threshold 12.5 %)
* rr-64 rtt_p999_us: +588.2 % (threshold 29.7 %)
* rr-1024-consume messages_per_s: -42.1 % (threshold 10.9 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29126 | 25392 | -12.8 % | 0.810 .. 0.909 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60232 | 61123 | +1.5 % | 1.010 .. 1.022 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.222 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 2287 | +772.3 % | 8.643 .. 8.808 | 42.9 % (measured spread) | worse, beyond 42.9 % |
| rr-64 | messages_per_s | 122502 | 20760 | -83.1 % | 0.169 .. 0.173 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14564 | 25557 | +75.5 % | 1.650 .. 1.781 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 5243 | +627.3 % | 7.273 .. 7.273 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 5412 | +588.2 % | 6.667 .. 7.188 | 29.7 % (measured spread) | worse, beyond 29.7 % |
| rr-1024 | messages_per_s | 203518 | 197054 | -3.2 % | 0.968 .. 0.976 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13662 | 13055 | -4.4 % | 0.955 .. 0.962 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6816 | -7.1 % | 0.929 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7864 | +0.0 % | 0.937 .. 1.067 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 199556 | 204009 | +2.2 % | 1.018 .. 1.023 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13860 | 13279 | -4.2 % | 0.955 .. 0.968 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 1.000 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 25002 | 23069 | -7.7 % | 0.917 .. 1.019 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 347410 | 338440 | -2.6 % | 0.974 .. 0.975 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6796 | 6470 | -4.8 % | 0.950 .. 0.958 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 355989 | 381586 | +7.2 % | 1.025 .. 1.072 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10281 | 9494 | -7.7 % | 0.918 .. 0.926 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 941579 | 580178 | -38.4 % | 0.611 .. 0.628 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2856 | 2986 | +4.6 % | 1.043 .. 1.056 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 497193 | 287944 | -42.1 % | 0.561 .. 0.591 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6425 | 6499 | +1.2 % | 0.999 .. 1.022 | 8.5 % (measured spread) | within |
