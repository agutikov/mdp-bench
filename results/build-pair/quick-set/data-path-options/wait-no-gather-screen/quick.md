# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=no_gather

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 143.1, 155.5, 143.2 | AC on, profile performance, governor performance x8, load 3.25/3.44/2.78 | AC on, profile performance, governor performance x8, load 4.35/4.53/3.61 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-no-gather/bench-release --rounds 3 --out runs/options/wait-no-gather-screen --no-build --only rr-1,rr-64,rr-1024,rr-4096,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-64 cpu_ns_per_unit: +29.6 % (threshold 7.4 %)
* rr-1024 messages_per_s: -13.5 % (threshold 6.5 %)
* rr-1024 cpu_ns_per_unit: +22.8 % (threshold 6 %)
* rr-4096 messages_per_s: -13.7 % (threshold 6 %)
* rr-4096 cpu_ns_per_unit: +23.2 % (threshold 6 %)
* oneway-4k messages_per_s: -10.7 % (threshold 6 %)
* oneway-4k cpu_ns_per_unit: +21.1 % (threshold 6 %)
* peers-16 cpu_ns_per_unit: +26.7 % (threshold 17.6 %)
* rr-1024-consume messages_per_s: -12.2 % (threshold 10.9 %)
* rr-1024-consume cpu_ns_per_unit: +18.2 % (threshold 8.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28942 | 29428 | +1.7 % | 1.015 .. 1.019 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60257 | 60399 | +0.2 % | 0.997 .. 1.004 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 0.889 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 49.15 | -81.3 % | 0.172 .. 0.187 | 42.9 % (measured spread) | better, beyond 42.9 % |
| rr-64 | messages_per_s | 122608 | 166090 | +35.5 % | 1.346 .. 1.362 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14543 | 18855 | +29.6 % | 1.294 .. 1.300 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 589.8 | -18.2 % | 0.818 .. 0.909 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 720.9 | -8.3 % | 0.917 .. 0.917 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 201886 | 174668 | -13.5 % | 0.859 .. 0.867 | 6.5 % (measured spread) | worse, beyond 6.5 % |
| rr-1024 | cpu_ns_per_unit | 13724 | 16856 | +22.8 % | 1.220 .. 1.231 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024 | rtt_p99_us | 7340 | 9437 | +28.6 % | 1.286 .. 1.286 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 9437 | +12.5 % | 1.125 .. 1.200 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 200430 | 172953 | -13.7 % | 0.852 .. 0.867 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 13842 | 17056 | +23.2 % | 1.228 .. 1.234 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | rtt_p99_us | 23069 | 27263 | +18.2 % | 1.182 .. 1.182 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24603 | 29360 | +19.3 % | 1.167 .. 1.218 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 347944 | 310739 | -10.7 % | 0.889 .. 0.899 | 6 % (measured spread) | worse, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 6801 | 8233 | +21.1 % | 1.206 .. 1.218 | 6 % (measured spread) | worse, beyond 6 % |
| peers-16 | messages_per_s | 356379 | 369950 | +3.8 % | 0.893 .. 1.116 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10312 | 13063 | +26.7 % | 1.249 .. 1.319 | 17.6 % (measured spread) | worse, beyond 17.6 % |
| oneway-4k-consume | messages_per_s | 942723 | 936380 | -0.7 % | 0.991 .. 1.004 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2865 | 2948 | +2.9 % | 1.016 .. 1.031 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 493687 | 433686 | -12.2 % | 0.871 .. 0.890 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6473 | 7648 | +18.2 % | 1.170 .. 1.190 | 8.5 % (measured spread) | worse, beyond 8.5 % |
