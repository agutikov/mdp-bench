# Quick set: A/B

A: mdp=de3f8f3c8af1 bench=1a445e8ffa31
B: mdp=482874a5709c bench=1a445e8ffa31

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 182, 182.3, 181.2, 181.8, 183.1, 181.5 | AC on, profile performance, governor performance x8, load 1.29/1.49/2.3 | AC on, profile performance, governor performance x8, load 4.65/4.1/3.48 |

    run_benchmarks.sh quick <repo>/build/sides/wake-before/mdp-bench/build/bench-release <repo>/build/sides/wake-after-5/mdp-bench/build/bench-release --no-build --rounds 6 --target rr-1:messages_per_s --target rr-1:cpu_ns_per_unit --target rr-64:messages_per_s --target rr-64:cpu_ns_per_unit --target loss-1:messages_per_s --target rr-16k:messages_per_s --target rr-16k:cpu_ns_per_unit --out runs/quick-wake-1

## Keep rule

targets: loss-1, rr-1, rr-16k, rr-64; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **kept**

* rr-1 rtt_p99_us: -98.4 %, better, beyond 12.5 %
* rr-64 rtt_p99_us: -72.7 %, better, beyond 12.5 %
* loss-1 messages_per_s: +39.2 %, better, beyond 6 %
* rr-16k messages_per_s: +61.9 %, better, beyond 6 %

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 694.1 | 28957 | +4072.0 % | 39.920 .. 42.574 | 11.5 % (measured spread) | better, beyond 11.5 % |
| rr-1 | cpu_ns_per_unit | 187621 | 60138 | -67.9 % | 0.309 .. 0.331 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1 | rtt_p99_us | 2359 | 36.86 | -98.4 % | 0.014 .. 0.017 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-1 | rtt_p999_us | 2748 | 262.1 | -90.5 % | 0.091 .. 0.100 | 42.9 % (measured spread) | better, beyond 42.9 % |
| rr-64 | messages_per_s | 33539 | 122947 | +266.6 % | 3.631 .. 3.687 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 24887 | 16623 | -33.2 % | 0.644 .. 0.685 | 6.6 % (measured spread) | better, beyond 6.6 % |
| rr-64 | rtt_p99_us | 2884 | 786.4 | -72.7 % | 0.273 .. 0.273 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-64 | rtt_p999_us | 3146 | 917.5 | -70.8 % | 0.269 .. 0.292 | 14.3 % (measured spread) | better, beyond 14.3 % |
| rr-1024 | messages_per_s | 188812 | 184703 | -2.2 % | 0.971 .. 0.984 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15410 | 15946 | +3.5 % | 1.032 .. 1.038 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7864 | +7.1 % | 1.071 .. 1.143 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 9437 | +12.5 % | 1.000 .. 1.125 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 185947 | 180692 | -2.8 % | 0.955 .. 0.980 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 15668 | 16238 | +3.6 % | 1.036 .. 1.040 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 25166 | 27263 | +8.3 % | 1.000 .. 1.083 | 12.5 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 27263 | 29360 | +7.7 % | 0.999 .. 1.077 | 12.5 % (measured spread) | within |
| loss-1 | messages_per_s | 11064 | 15398 | +39.2 % | 1.335 .. 1.420 | 6 % (measured spread) | better, beyond 6 % |
| loss-1 | cpu_ns_per_unit | 42362 | 37993 | -10.3 % | 0.878 .. 0.914 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 218104 | 201327 | -7.7 % | 0.923 .. 0.923 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 218104 | 201327 | -7.7 % | 0.923 .. 0.923 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 332111 | 330132 | -0.6 % | 0.987 .. 1.002 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 7878 | 8277 | +5.1 % | 1.042 .. 1.064 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 333329 | 343384 | +3.0 % | 0.911 .. 1.182 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 11174 | 12219 | +9.4 % | 1.076 .. 1.115 | 16.4 % (measured spread) | within |
| mixed | messages_per_s | 27137 | 61219 | +125.6 % | 1.959 .. 2.657 | 43.5 % (measured spread) | better, beyond 43.5 % |
| mixed | cpu_ns_per_unit | 33568 | 26664 | -20.6 % | 0.687 .. 0.902 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 33554 | +0.0 % | 0.117 .. 1.000 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 37749 | 33554 | -11.1 % | 0.889 .. 1.000 | 34.8 % (measured spread) | within |
| rr-16k | messages_per_s | 30545 | 49463 | +61.9 % | 1.585 .. 1.661 | 6 % (measured spread) | better, beyond 6 % |
| rr-16k | cpu_ns_per_unit | 59438 | 57494 | -3.3 % | 0.956 .. 0.977 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 3146 | 2097 | -33.3 % | 0.625 .. 0.667 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-16k | rtt_p999_us | 3670 | 2621 | -28.6 % | 0.667 .. 0.786 | 12.5 % (measured spread) | better, beyond 12.5 % |
| bulk-1m | payload_gbytes_per_s | 1.806 | 1.838 | +1.8 % | 1.009 .. 1.027 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1682030 | 1707126 | +1.5 % | 1.010 .. 1.022 | 5 % (measured spread) | within |
