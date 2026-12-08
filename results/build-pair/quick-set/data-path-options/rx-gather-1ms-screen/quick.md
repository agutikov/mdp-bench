# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=1000us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 126, 125.8, 126.1 | AC on, profile performance, governor performance x8, load 3.51/3.57/3.64 | AC on, profile performance, governor performance x8, load 3.97/3.69/3.66 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-1ms/bench-release --rounds 3 --out runs/options/rx-gather-1ms-screen --no-build --only rr-1,rr-64,rr-1024,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-64 messages_per_s: -71.8 % (threshold 6 %)
* rr-64 cpu_ns_per_unit: +63.0 % (threshold 7.4 %)
* rr-64 rtt_p99_us: +300.0 % (threshold 12.5 %)
* rr-64 rtt_p999_us: +300.0 % (threshold 29.7 %)
* peers-16 cpu_ns_per_unit: +28.2 % (threshold 17.6 %)
* oneway-4k-consume messages_per_s: -60.2 % (threshold 45.4 %)
* oneway-4k-consume cpu_ns_per_unit: +12.1 % (threshold 11.7 %)
* rr-1024-consume messages_per_s: -56.4 % (threshold 10.9 %)
* rr-1024-consume cpu_ns_per_unit: +27.2 % (threshold 8.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28998 | 29058 | +0.2 % | 1.001 .. 1.002 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60422 | 60512 | +0.1 % | 1.000 .. 1.002 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 0.900 .. 1.125 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 121024 | 34129 | -71.8 % | 0.277 .. 0.282 | 6 % (measured spread) | worse, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14742 | 24031 | +63.0 % | 1.613 .. 1.761 | 7.4 % (measured spread) | worse, beyond 7.4 % |
| rr-64 | rtt_p99_us | 720.9 | 2884 | +300.0 % | 4.000 .. 4.364 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 3146 | +300.0 % | 4.000 .. 4.333 | 29.7 % (measured spread) | worse, beyond 29.7 % |
| rr-1024 | messages_per_s | 203007 | 200185 | -1.4 % | 0.985 .. 0.987 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13666 | 13736 | +0.5 % | 1.003 .. 1.005 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6291 | -14.3 % | 0.857 .. 0.923 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7340 | -6.7 % | 0.875 .. 0.933 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 347448 | 356715 | +2.7 % | 1.026 .. 1.028 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6794 | 6460 | -4.9 % | 0.951 .. 0.952 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 368703 | 242487 | -34.2 % | 0.610 .. 0.658 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10387 | 13316 | +28.2 % | 1.270 .. 1.289 | 17.6 % (measured spread) | worse, beyond 17.6 % |
| oneway-4k-consume | messages_per_s | 938670 | 373123 | -60.2 % | 0.390 .. 0.398 | 45.4 % (measured spread) | worse, beyond 45.4 % |
| oneway-4k-consume | cpu_ns_per_unit | 2865 | 3212 | +12.1 % | 1.116 .. 1.130 | 11.7 % (measured spread) | worse, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 495901 | 216454 | -56.4 % | 0.434 .. 0.441 | 10.9 % (measured spread) | worse, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6433 | 8183 | +27.2 % | 1.263 .. 1.284 | 8.5 % (measured spread) | worse, beyond 8.5 % |
