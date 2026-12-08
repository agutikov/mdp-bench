# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=200us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 127, 138.8, 127 | AC on, profile performance, governor performance x8, load 3.51/3.64/3.63 | AC on, profile performance, governor performance x8, load 4.12/3.81/3.72 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-200us/bench-release --rounds 3 --out runs/options/rx-gather-200us-screen --no-build --only rr-1,rr-64,rr-1024,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-64 messages_per_s: -7.5 % (threshold 6 %)
* rr-64 rtt_p99_us: +18.2 % (threshold 12.5 %)
* rr-1024-consume messages_per_s: -13.2 % (threshold 10.9 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29084 | 29040 | -0.2 % | 0.994 .. 1.002 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60205 | 60466 | +0.4 % | 0.996 .. 1.010 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.125 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 122897 | 113734 | -7.5 % | 0.923 .. 0.934 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14546 | 14368 | -1.2 % | 0.983 .. 0.991 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 852 | +18.2 % | 1.182 .. 1.182 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 917.5 | +16.7 % | 1.167 .. 1.167 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 202686 | 202634 | -0.0 % | 0.998 .. 1.002 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13670 | 13647 | -0.2 % | 0.995 .. 1.001 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8330 | 7864 | -5.6 % | 0.944 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 347741 | 360821 | +3.8 % | 1.037 .. 1.043 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6791 | 6479 | -4.6 % | 0.952 .. 0.957 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 402884 | 324886 | -19.4 % | 0.745 .. 0.912 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10356 | 10640 | +2.7 % | 1.007 .. 1.027 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 944906 | 718583 | -24.0 % | 0.757 .. 0.779 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2857 | 3009 | +5.3 % | 1.050 .. 1.059 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 492152 | 427080 | -13.2 % | 0.850 .. 0.868 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6481 | 6658 | +2.7 % | 1.027 .. 1.045 | 8.5 % (measured spread) | within |
