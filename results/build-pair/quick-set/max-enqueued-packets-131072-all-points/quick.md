# Quick set: A/B

A: mdp=aea5661c966d bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 220.5, 208.3, 220.8, 208.4, 208.5, 207.7 | AC on, profile performance, governor performance x8, load 3.65/4/4.02 | AC on, profile performance, governor performance x8, load 4.84/4.74/4.32 |

    run_benchmarks.sh quick build/sides/window-after/mdp-bench/build/bench-release build/sides/s17-a-final/bench-release --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --rounds 6 --target oneway-4k-consume:messages_per_s --out runs/s17-retune-span131

## Keep rule

targets: oneway-4k-consume; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **kept**

* oneway-4k-consume messages_per_s: +26.0 %, better, beyond 6 %

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29034 | 29017 | -0.1 % | 0.999 .. 1.007 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60232 | 60026 | -0.3 % | 0.988 .. 1.000 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 128549 | 128179 | -0.3 % | 0.990 .. 1.007 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 15790 | 15845 | +0.4 % | 0.999 .. 1.010 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 852 | 852 | +0.0 % | 1.000 .. 1.154 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 195247 | 196032 | +0.4 % | 0.997 .. 1.012 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15158 | 15156 | -0.0 % | 0.998 .. 1.001 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.125 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 192333 | 192870 | +0.3 % | 0.999 .. 1.006 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 15323 | 15328 | +0.0 % | 0.997 .. 1.002 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 25166 | 25166 | +0.0 % | 1.000 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 26948 | 26985 | +0.1 % | 0.964 .. 1.045 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15318 | 15388 | +0.5 % | 0.997 .. 1.021 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 35940 | 36199 | +0.7 % | 0.965 .. 1.015 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 337238 | 341947 | +1.4 % | 1.005 .. 1.028 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8092 | 7997 | -1.2 % | 0.984 .. 0.994 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 375023 | 355555 | -5.2 % | 0.902 .. 1.046 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10877 | 11439 | +5.2 % | 1.035 .. 1.070 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 61134 | 62601 | +2.4 % | 0.863 .. 1.217 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 25886 | 24989 | -3.5 % | 0.862 .. 1.126 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 32506 | -3.1 % | 0.117 .. 1.067 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 50176 | 50336 | +0.3 % | 0.992 .. 1.015 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 56702 | 56462 | -0.4 % | 0.977 .. 1.011 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1966 | 1966 | +0.0 % | 0.937 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2621 | 2359 | -10.0 % | 0.900 .. 1.000 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.84 | 1.838 | -0.1 % | 0.994 .. 1.011 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1700985 | 1697420 | -0.2 % | 0.984 .. 1.005 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 365560 | 460563 | +26.0 % | 1.204 .. 1.327 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4479 | 4251 | -5.1 % | 0.937 .. 0.982 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 356963 | 382264 | +7.1 % | 1.040 .. 1.090 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 7781 | 7778 | -0.0 % | 0.996 .. 1.018 | 6 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | a | 4 | excluded: placement: Cpus_allowed_list differs from 0,2,4,6,8,10,12,14: {'req16': '16'} |
