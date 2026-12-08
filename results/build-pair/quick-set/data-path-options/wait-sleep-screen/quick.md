# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=fixed_sleep;send_wait_pause=20us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 143.3, 144, 144 | AC on, profile performance, governor performance x8, load 3.57/3.82/3.79 | AC on, profile performance, governor performance x8, load 3.64/3.65/3.72 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-sleep/bench-release --rounds 3 --out runs/options/wait-sleep-screen --no-build --only rr-1,rr-64,rr-1024,rr-4096,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-1 messages_per_s: -66.4 % (threshold 17.3 %)
* rr-1 rtt_p99_us: +300.0 % (threshold 12.5 %)
* rr-1024 cpu_ns_per_unit: +7.4 % (threshold 6 %)
* rr-4096 cpu_ns_per_unit: +7.3 % (threshold 6 %)
* oneway-4k cpu_ns_per_unit: +7.9 % (threshold 6 %)
* peers-16 cpu_ns_per_unit: +28.4 % (threshold 17.6 %)
* oneway-4k-consume cpu_ns_per_unit: +16.0 % (threshold 11.7 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28595 | 9620 | -66.4 % | 0.331 .. 0.361 | 17.3 % (measured spread) | worse, beyond 17.3 % |
| rr-1 | cpu_ns_per_unit | 60635 | 45759 | -24.5 % | 0.751 .. 0.759 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1 | rtt_p99_us | 40.96 | 163.8 | +300.0 % | 3.333 .. 4.445 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-1 | rtt_p999_us | 262.1 | 180.2 | -31.3 % | 0.687 .. 0.937 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 122512 | 188300 | +53.7 % | 1.504 .. 1.548 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14569 | 15489 | +6.3 % | 1.058 .. 1.074 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 524.3 | -27.3 % | 0.667 .. 0.727 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-64 | rtt_p999_us | 852 | 655.4 | -23.1 % | 0.750 .. 1.000 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 202015 | 193491 | -4.2 % | 0.947 .. 0.958 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13688 | 14699 | +7.4 % | 1.067 .. 1.074 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024 | rtt_p99_us | 7340 | 7864 | +7.1 % | 1.071 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 1.000 .. 1.125 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 199838 | 191023 | -4.4 % | 0.938 .. 0.959 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13879 | 14887 | +7.3 % | 1.073 .. 1.082 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | rtt_p99_us | 23069 | 25166 | +9.1 % | 1.091 .. 1.091 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24897 | 25166 | +1.1 % | 1.011 .. 1.128 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 347995 | 347733 | -0.1 % | 0.892 .. 1.000 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6781 | 7318 | +7.9 % | 1.074 .. 1.190 | 6 % (measured spread) | worse, beyond 6 % |
| peers-16 | messages_per_s | 353902 | 352053 | -0.5 % | 0.951 .. 1.024 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10278 | 13194 | +28.4 % | 1.263 .. 1.416 | 17.6 % (measured spread) | worse, beyond 17.6 % |
| oneway-4k-consume | messages_per_s | 942981 | 907199 | -3.8 % | 0.940 .. 0.988 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2866 | 3324 | +16.0 % | 1.139 .. 1.181 | 11.7 % (measured spread) | worse, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 489554 | 469229 | -4.2 % | 0.939 .. 0.961 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6486 | 6973 | +7.5 % | 1.072 .. 1.088 | 8.5 % (measured spread) | within |
