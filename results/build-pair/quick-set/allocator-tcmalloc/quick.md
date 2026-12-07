# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 209.1, 209, 207.9, 261.6, 221.4, 209.1 | AC on, profile performance, governor performance x8, load 3.35/3.85/3.99 | AC on, profile performance, governor performance x8, load 4.05/3.95/4.04 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/payload-tcmalloc/bench-release --no-build --rounds 6 --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --target oneway-4k-consume:cpu_ns_per_unit --target rr-1024-consume:cpu_ns_per_unit --out runs/quick-alloc-tcmalloc

## Worse beyond the threshold

* mixed rtt_p99_us: +69.9 % (threshold 12.5 %)

## Keep rule

targets: oneway-4k-consume, rr-1024-consume; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **not kept**

* oneway-4k-consume cpu_ns_per_unit: -5.4 %, within
* rr-1024-consume cpu_ns_per_unit: -9.2 %, better, beyond 6 %

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28952 | 29081 | +0.4 % | 0.998 .. 1.010 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60225 | 60009 | -0.4 % | 0.985 .. 1.006 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 38.91 | 40.96 | +5.3 % | 0.900 .. 1.111 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 122601 | 129659 | +5.8 % | 1.041 .. 1.070 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 16706 | 15669 | -6.2 % | 0.932 .. 0.944 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 917.5 | 884.7 | -3.6 % | 0.929 .. 1.067 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 184198 | 195581 | +6.2 % | 1.050 .. 1.067 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15974 | 15210 | -4.8 % | 0.945 .. 0.956 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7602 | -3.3 % | 0.875 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.000 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 179880 | 191212 | +6.3 % | 1.049 .. 1.069 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 16274 | 15454 | -5.0 % | 0.944 .. 0.961 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 27263 | 25166 | -7.7 % | 0.923 .. 0.923 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 29360 | 27263 | -7.1 % | 0.906 .. 1.000 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15336 | 15318 | -0.1 % | 0.984 .. 1.016 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 37806 | 36714 | -2.9 % | 0.944 .. 0.992 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 328739 | 355231 | +8.1 % | 1.049 .. 1.093 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 8283 | 7829 | -5.5 % | 0.934 .. 0.949 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 344579 | 375515 | +9.0 % | 1.059 .. 1.321 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 12131 | 11255 | -7.2 % | 0.905 .. 0.932 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 60873 | 62161 | +2.1 % | 0.927 .. 1.202 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 25708 | 24756 | -3.7 % | 0.885 .. 1.001 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 19137 | 32506 | +69.9 % | 0.667 .. 8.615 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 0.889 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 49659 | 51930 | +4.6 % | 1.035 .. 1.066 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 57150 | 53972 | -5.6 % | 0.923 .. 0.955 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 2032 | 1966 | -3.2 % | 0.833 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2621 | 2359 | -10.0 % | 0.900 .. 1.000 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.83 | 1.843 | +0.7 % | 1.000 .. 1.054 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1704810 | 1691068 | -0.8 % | 0.968 .. 0.993 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 377243 | 386860 | +2.5 % | 0.961 .. 1.205 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4835 | 4572 | -5.4 % | 0.939 .. 0.970 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 318804 | 330129 | +3.6 % | 1.030 .. 1.054 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 9268 | 8418 | -9.2 % | 0.903 .. 0.928 | 6 % (measured spread) | better, beyond 6 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 3 | excluded: verdict_failed: bounded_memory |
| peers-16 | a | 4 | not run: failed: timeout after 67 s (duration, drain and grace): still running: resp |
| peers-16 | b | 5 | excluded: verdict_failed: bounded_memory |
