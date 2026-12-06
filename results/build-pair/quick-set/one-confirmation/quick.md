# Quick set: A/B

A: mdp=3c08667c8b4c bench=6651d6776ab3
B: mdp=fb53178cbe4a bench=a986b696c787

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 194.8, 188.3, 182.2, 183.3, 196.2, 207.5 | AC on, profile performance, governor performance x8, load 0.64/2.12/2.52 | AC on, profile performance, governor performance x8, load 3.62/3.62/3.41 |

    run_benchmarks.sh quick build/sides/unoptimized-peer/mdp-bench/build/bench-release build/sides/confirm-1-after/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/quick-confirm-1 --target rr-1024 --target rr-1024:cpu_ns_per_unit --target rr-4096 --target rr-4096:cpu_ns_per_unit --target oneway-4k --target oneway-4k:cpu_ns_per_unit

## Keep rule

targets: oneway-4k, rr-1024, rr-4096; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **kept**

* rr-1024 cpu_ns_per_unit: -19.9 %, better, beyond 6 %
* rr-4096 cpu_ns_per_unit: -19.4 %, better, beyond 6 %
* oneway-4k cpu_ns_per_unit: -17.1 %, better, beyond 6 %

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 741.6 | 710 | -4.3 % | 0.925 .. 0.967 | 11.5 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 207234 | 180146 | -13.1 % | 0.840 .. 0.928 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1 | rtt_p99_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 2595 | 2621 | +1.0 % | 0.890 .. 1.111 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 29814 | 34016 | +14.1 % | 1.115 .. 1.156 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 27346 | 23863 | -12.7 % | 0.842 .. 0.913 | 6.6 % (measured spread) | better, beyond 6.6 % |
| rr-64 | rtt_p99_us | 3146 | 2884 | -8.3 % | 0.917 .. 0.917 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 3408 | 3146 | -7.7 % | 0.857 .. 1.000 | 14.3 % (measured spread) | within |
| rr-1024 | messages_per_s | 146230 | 187208 | +28.0 % | 1.275 .. 1.395 | 6.5 % (measured spread) | better, beyond 6.5 % |
| rr-1024 | cpu_ns_per_unit | 19345 | 15497 | -19.9 % | 0.760 .. 0.803 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024 | rtt_p99_us | 9437 | 7340 | -22.2 % | 0.636 .. 0.778 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 11534 | 8913 | -22.7 % | 0.727 .. 0.818 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 143870 | 183378 | +27.5 % | 1.261 .. 1.349 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 19661 | 15855 | -19.4 % | 0.771 .. 0.810 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | rtt_p99_us | 33554 | 27263 | -18.8 % | 0.750 .. 0.875 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-4096 | rtt_p999_us | 37749 | 28312 | -25.0 % | 0.134 .. 0.823 | 12.5 % (measured spread) | better, beyond 12.5 % |
| loss-1 | messages_per_s | 10767 | 11035 | +2.5 % | 1.015 .. 1.036 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 46870 | 42340 | -9.7 % | 0.887 .. 0.931 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 278727 | 330160 | +18.5 % | 1.174 .. 1.203 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 9490 | 7867 | -17.1 % | 0.827 .. 0.838 | 6 % (measured spread) | better, beyond 6 % |
| peers-16 | messages_per_s | 304221 | 335783 | +10.4 % | 1.024 .. 1.261 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 14064 | 11404 | -18.9 % | 0.811 .. 0.823 | 16.4 % (measured spread) | better, beyond 16.4 % |
| mixed | messages_per_s | 24911 | 26606 | +6.8 % | 0.976 .. 1.105 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 39587 | 33555 | -15.2 % | 0.833 .. 0.932 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 37749 | 37749 | +0.0 % | 1.000 .. 1.052 | 34.8 % (measured spread) | within |
| rr-16k | messages_per_s | 28663 | 30655 | +6.9 % | 1.045 .. 1.091 | 6 % (measured spread) | better, beyond 6 % |
| rr-16k | cpu_ns_per_unit | 64933 | 58879 | -9.3 % | 0.893 .. 0.923 | 6 % (measured spread) | better, beyond 6 % |
| rr-16k | rtt_p99_us | 3408 | 3146 | -7.7 % | 0.923 .. 1.000 | 12.5 % (measured spread) | within |
| rr-16k | rtt_p999_us | 3932 | 3670 | -6.7 % | 0.833 .. 1.000 | 12.5 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.787 | 1.795 | +0.4 % | 0.995 .. 1.030 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1697407 | 1688523 | -0.5 % | 0.971 .. 0.999 | 5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | a | 5 | excluded: verdict_failed: bounded_memory |
