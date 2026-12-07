# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 208.6, 208.2, 207.5, 207.5, 210.7, 207.3 | AC on, profile performance, governor performance x8, load 4.05/3.95/4.04 | AC on, profile performance, governor performance x8, load 4.64/4.08/4.03 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/payload-mimalloc/bench-release --no-build --rounds 6 --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --target oneway-4k-consume:cpu_ns_per_unit --target rr-1024-consume:cpu_ns_per_unit --out runs/quick-alloc-mimalloc

## Worse beyond the threshold

* mixed rtt_p99_us: +294.3 % (threshold 12.5 %)

## Keep rule

targets: oneway-4k-consume, rr-1024-consume; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **not kept**

* oneway-4k-consume cpu_ns_per_unit: -4.1 %, within
* rr-1024-consume cpu_ns_per_unit: -7.8 %, better, beyond 6 %

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28960 | 28979 | +0.1 % | 0.988 .. 1.003 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60204 | 60270 | +0.1 % | 0.999 .. 1.005 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.100 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 123069 | 126602 | +2.9 % | 1.018 .. 1.038 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 16670 | 15931 | -4.4 % | 0.945 .. 0.960 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 884.7 | 852 | -3.7 % | 0.929 .. 1.286 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 184640 | 189899 | +2.8 % | 1.023 .. 1.035 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15970 | 15549 | -2.6 % | 0.971 .. 0.980 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.875 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.000 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 181074 | 185896 | +2.7 % | 1.022 .. 1.037 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 16243 | 15782 | -2.8 % | 0.968 .. 0.975 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 27263 | 25166 | -7.7 % | 0.923 .. 0.923 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 28312 | 27263 | -3.7 % | 0.867 .. 8.246 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15150 | 15177 | +0.2 % | 0.952 .. 1.031 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 38184 | 37464 | -1.9 % | 0.950 .. 1.004 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 327264 | 345198 | +5.5 % | 1.038 .. 1.067 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8345 | 7894 | -5.4 % | 0.939 .. 0.952 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 315896 | 276669 | -12.4 % | 0.656 .. 1.106 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 12127 | 13566 | +11.9 % | 0.930 .. 1.290 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 65024 | 63823 | -1.8 % | 0.840 .. 1.327 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 24877 | 24737 | -0.6 % | 0.773 .. 1.134 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 4588 | 18088 | +294.3 % | 0.094 .. 10.667 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 0.940 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 49276 | 51618 | +4.8 % | 1.020 .. 1.055 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 57616 | 54641 | -5.2 % | 0.939 .. 0.978 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 2097 | 1966 | -6.3 % | 0.937 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2621 | 2359 | -10.0 % | 0.818 .. 1.000 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.832 | 1.862 | +1.6 % | 1.013 .. 1.019 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1705783 | 1677817 | -1.6 % | 0.975 .. 0.988 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 376289 | 372725 | -0.9 % | 0.950 .. 1.054 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4813 | 4614 | -4.1 % | 0.939 .. 0.967 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 322504 | 335468 | +4.0 % | 1.016 .. 1.055 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 9219 | 8505 | -7.8 % | 0.917 .. 0.926 | 6 % (measured spread) | better, beyond 6 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 2 | excluded: verdict_failed: bounded_memory |
| peers-16 | b | 4 | excluded: verdict_failed: bounded_memory |
| peers-16 | b | 5 | excluded: verdict_failed: bounded_memory |
| peers-16 | b | 6 | excluded: verdict_failed: bounded_memory |
