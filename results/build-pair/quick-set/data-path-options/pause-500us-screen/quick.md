# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=500us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 143.7, 155.4, 142.8 | AC on, profile performance, governor performance x8, load 3.64/3.56/3.62 | AC on, profile performance, governor performance x8, load 4.49/3.86/3.69 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-500us/bench-release --rounds 3 --out runs/options/pause-500us-screen --no-build --only rr-1,rr-64,rr-1024,rr-4096,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-1 rtt_p999_us: +150.0 % (threshold 42.9 %)
* rr-64 messages_per_s: -47.8 % (threshold 6 %)
* rr-64 cpu_ns_per_unit: +32.9 % (threshold 7.4 %)
* rr-64 rtt_p99_us: +136.4 % (threshold 12.5 %)
* rr-64 rtt_p999_us: +200.0 % (threshold 29.7 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29134 | 28260 | -3.0 % | 0.967 .. 0.971 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60089 | 60861 | +1.3 % | 1.012 .. 1.014 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.125 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 655.4 | +150.0 % | 2.500 .. 2.500 | 42.9 % (measured spread) | worse, beyond 42.9 % |
| rr-64 | messages_per_s | 122431 | 63927 | -47.8 % | 0.512 .. 0.526 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14580 | 19379 | +32.9 % | 1.317 .. 1.346 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 1704 | +136.4 % | 2.364 .. 2.364 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 2359 | +200.0 % | 2.878 .. 3.000 | 29.7 % (measured spread) | worse, beyond 29.7 % |
| rr-1024 | messages_per_s | 202095 | 207115 | +2.5 % | 1.020 .. 1.027 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13698 | 13256 | -3.2 % | 0.966 .. 0.971 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6291 | -14.3 % | 0.857 .. 0.857 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 7864 | -6.3 % | 0.937 .. 0.937 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 199635 | 204681 | +2.5 % | 1.024 .. 1.026 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13863 | 13449 | -3.0 % | 0.969 .. 0.975 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 1.000 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24615 | 23069 | -6.3 % | 0.922 .. 0.941 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 347932 | 346182 | -0.5 % | 0.990 .. 0.996 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6789 | 6855 | +1.0 % | 1.009 .. 1.011 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 357105 | 348766 | -2.3 % | 0.908 .. 1.023 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10304 | 10063 | -2.3 % | 0.972 .. 1.009 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 939927 | 887988 | -5.5 % | 0.944 .. 0.950 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2866 | 2878 | +0.4 % | 0.992 .. 1.015 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 490116 | 474129 | -3.3 % | 0.965 .. 0.996 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6506 | 6314 | -3.0 % | 0.959 .. 0.981 | 8.5 % (measured spread) | within |
