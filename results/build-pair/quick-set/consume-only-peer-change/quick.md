# Quick set: A/B

A: mdp=3c08667c8b4c bench=6651d6776ab3
B: mdp=3c08667c8b4c bench=c9866f0106a2

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 185.6, 185.1, 180.7, 200.6, 190.7, 184 | AC on, profile performance, governor performance x8, load 4.27/3.4/3.26 | AC on, profile performance, governor performance x8, load 4.39/3.81/3.46 |

    run_benchmarks.sh quick <repo>/build/sides/unoptimized-peer/mdp-bench/build/bench-release <repo>/build/sides/consume-unoptimized/mdp-bench/build/bench-release --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m --rounds 6 --no-build --out runs/quick-peer-change-1

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 750.1 | 740.9 | -1.2 % | 0.981 .. 1.000 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 213048 | 218788 | +2.7 % | 1.004 .. 1.036 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 2621 | 2621 | +0.0 % | 0.900 .. 1.111 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 28908 | 29052 | +0.5 % | 0.987 .. 1.015 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 28653 | 28317 | -1.2 % | 0.982 .. 1.027 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 3408 | 3395 | -0.4 % | 0.923 .. 1.075 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 147576 | 147859 | +0.2 % | 0.998 .. 1.022 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 19199 | 19151 | -0.2 % | 0.994 .. 1.002 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 9437 | 9437 | +0.0 % | 0.900 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 11534 | 11534 | +0.0 % | 0.769 .. 1.273 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 145850 | 145481 | -0.3 % | 0.993 .. 1.007 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 19502 | 19598 | +0.5 % | 0.997 .. 1.012 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 33554 | 33554 | +0.0 % | 0.937 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 37749 | 37749 | +0.0 % | 0.900 .. 6.222 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 10762 | 10685 | -0.7 % | 0.991 .. 1.006 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 46665 | 46413 | -0.5 % | 0.969 .. 1.016 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 278940 | 279470 | +0.2 % | 0.998 .. 1.212 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 9478 | 9489 | +0.1 % | 0.893 .. 1.008 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 306581 | 301214 | -1.8 % | 0.925 .. 1.425 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 13773 | 13711 | -0.5 % | 0.874 .. 1.030 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 19358 | 19250 | -0.6 % | 0.934 .. 1.043 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 57145 | 57977 | +1.5 % | 0.997 .. 1.111 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 37749 | 37749 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 40749 | 41342 | +1.5 % | 0.900 .. 1.111 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 28525 | 28424 | -0.4 % | 0.982 .. 1.010 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 64825 | 64686 | -0.2 % | 0.974 .. 1.019 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 3408 | 3408 | +0.0 % | 0.923 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 3932 | 3932 | +0.0 % | 0.833 .. 1.071 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.787 | 1.79 | +0.2 % | 0.997 .. 1.031 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1702090 | 1693850 | -0.5 % | 0.990 .. 1.001 | 5 % (measured spread) | within |
