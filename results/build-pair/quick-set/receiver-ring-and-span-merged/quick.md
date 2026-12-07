# Quick set: A/B

A: mdp=d6072f6664c8 bench=2989b7de8843
B: mdp=e8c66d10f066 bench=2989b7de8843

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 208.6, 220.3, 207.5, 213.3, 220.2, 208.1 | AC on, profile performance, governor performance x8, load 0.81/2.61/3.54 | AC on, profile performance, governor performance x8, load 3.69/3.76/3.83 |

    run_benchmarks.sh quick build/sides/s17-before/mdp-bench/build/bench-release build/sides/s17-merged/mdp-bench/build/bench-release --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --rounds 6 --target oneway-4k-consume:messages_per_s --out runs/s17-ab-merged

## Keep rule

targets: oneway-4k-consume; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **kept**

* oneway-4k-consume messages_per_s: +27.8 %, better, beyond 6 %

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29055 | 29164 | +0.4 % | 0.987 .. 1.009 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60080 | 60058 | -0.0 % | 0.994 .. 1.016 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.111 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 123148 | 128568 | +4.4 % | 1.037 .. 1.055 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 16639 | 15799 | -5.1 % | 0.946 .. 0.955 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 917.5 | 852 | -7.1 % | 0.929 .. 1.000 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 184947 | 195485 | +5.7 % | 1.052 .. 1.065 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15949 | 15145 | -5.0 % | 0.944 .. 0.952 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.015 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 181671 | 192794 | +6.1 % | 1.056 .. 1.082 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 16200 | 15324 | -5.4 % | 0.938 .. 0.950 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 27263 | 25166 | -7.7 % | 0.923 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 28312 | 26214 | -7.4 % | 0.857 .. 1.000 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15250 | 15291 | +0.3 % | 0.988 .. 1.033 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 38095 | 35561 | -6.7 % | 0.900 .. 0.956 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 327819 | 341141 | +4.1 % | 1.030 .. 1.047 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8308 | 8083 | -2.7 % | 0.969 .. 0.978 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 328978 | 355711 | +8.1 % | 0.971 .. 1.223 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 12070 | 11445 | -5.2 % | 0.919 .. 0.992 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 54605 | 60946 | +11.6 % | 1.021 .. 1.303 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 27259 | 25227 | -7.5 % | 0.793 .. 0.998 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 33554 | +0.0 % | 0.109 .. 1.000 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 50106 | 50262 | +0.3 % | 0.998 .. 1.011 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 56866 | 56686 | -0.3 % | 0.983 .. 1.010 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1966 | 1966 | +0.0 % | 0.937 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2359 | 2359 | +0.0 % | 0.818 .. 1.000 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.833 | 1.842 | +0.5 % | 0.997 .. 1.048 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1702176 | 1697048 | -0.3 % | 0.973 .. 1.003 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 375423 | 479928 | +27.8 % | 1.220 .. 1.336 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 4814 | 4233 | -12.1 % | 0.857 .. 0.892 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | messages_per_s | 322334 | 382896 | +18.8 % | 1.176 .. 1.202 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 9186 | 7783 | -15.3 % | 0.843 .. 0.851 | 6 % (measured spread) | better, beyond 6 % |
