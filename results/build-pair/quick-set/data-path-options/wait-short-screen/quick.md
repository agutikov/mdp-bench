# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait=gather_after_short_wait;send_wait_interval=50us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 143.4, 143.1, 142.7 | AC on, profile performance, governor performance x8, load 4.38/4.5/3.72 | AC on, profile performance, governor performance x8, load 3.71/4.15/3.88 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/wait-short/bench-release --rounds 3 --out runs/options/wait-short-screen --no-build --only rr-1,rr-64,rr-1024,rr-4096,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-1 messages_per_s: -87.4 % (threshold 17.3 %)
* rr-1 rtt_p99_us: +1209.1 % (threshold 12.5 %)
* rr-1 rtt_p999_us: +125.0 % (threshold 42.9 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28085 | 3544 | -87.4 % | 0.122 .. 0.127 | 17.3 % (measured spread) | worse, beyond 17.3 % |
| rr-1 | cpu_ns_per_unit | 61151 | 64279 | +5.1 % | 1.034 .. 1.063 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 45.05 | 589.8 | +1209.1 % | 12.000 .. 16.000 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-1 | rtt_p999_us | 262.1 | 589.8 | +125.0 % | 2.250 .. 2.500 | 42.9 % (measured spread) | worse, beyond 42.9 % |
| rr-64 | messages_per_s | 120441 | 124515 | +3.4 % | 1.023 .. 1.047 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14843 | 13889 | -6.4 % | 0.919 .. 0.943 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 720.9 | -8.3 % | 0.917 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 1180 | 852 | -27.8 % | 0.692 .. 0.917 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 201942 | 203370 | +0.7 % | 1.006 .. 1.014 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13745 | 13556 | -1.4 % | 0.980 .. 0.986 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 1.000 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 198781 | 201395 | +1.3 % | 1.001 .. 1.013 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13921 | 13664 | -1.8 % | 0.977 .. 0.986 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 0.917 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 25166 | 24071 | -4.4 % | 0.956 .. 1.000 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 347346 | 357432 | +2.9 % | 1.028 .. 1.030 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6804 | 6692 | -1.6 % | 0.983 .. 0.984 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 360113 | 347251 | -3.6 % | 0.880 .. 1.121 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10330 | 9764 | -5.5 % | 0.934 .. 0.968 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 923996 | 946954 | +2.5 % | 1.000 .. 1.029 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2895 | 2849 | -1.6 % | 0.975 .. 1.017 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 486017 | 476151 | -2.0 % | 0.980 .. 0.991 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6546 | 6643 | +1.5 % | 1.007 .. 1.015 | 8.5 % (measured spread) | within |
