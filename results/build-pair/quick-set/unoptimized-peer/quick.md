# Quick set: A/B

A: mdp=3c08667c8b4c bench=6651d6776ab3
B: mdp=3c08667c8b4c bench=6651d6776ab3

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 188.5, 198.5, 186.6, 177.5, 187.2, 194.2 | AC on, profile performance, governor performance x8, load 0.67/1.25/2.39 | AC on, profile performance, governor performance x8, load 3.78/3.47/3.21 |
| 2 | 6 | 0, 0, 0, 0, 43.6, 33.6 | AC on, profile performance, governor performance x8, load 3.01/3.31/3.16 | AC on, profile performance, governor performance x8, load 3.74/3.56/3.27 |

    run_benchmarks.sh quick build/sides/unoptimized-peer/mdp-bench/build/bench-release <repo>/build/sides/unoptimized-peer/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/quick-self-1
    run_benchmarks.sh quick build/sides/unoptimized-peer/mdp-bench/build/bench-release <repo>/build/sides/unoptimized-peer/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/quick-self-1

## Worse beyond the threshold

* peers-16 messages_per_s: -6.9 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 737.1 | 738.1 | +0.1 % | 0.974 .. 1.031 | 6 % (floor (no measured spread)) | within |
| rr-1 | cpu_ns_per_unit | 216087 | 211948 | -1.9 % | 0.946 .. 1.001 | 6 % (floor (no measured spread)) | within |
| rr-1 | rtt_p99_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| rr-1 | rtt_p999_us | 2621 | 2621 | +0.0 % | 0.900 .. 1.115 | 12.5 % (floor (no measured spread)) | within |
| rr-64 | messages_per_s | 29403 | 29430 | +0.1 % | 0.990 .. 1.014 | 6 % (floor (no measured spread)) | within |
| rr-64 | cpu_ns_per_unit | 27837 | 28163 | +1.2 % | 0.990 .. 1.023 | 6 % (floor (no measured spread)) | within |
| rr-64 | rtt_p99_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| rr-64 | rtt_p999_us | 3408 | 3408 | +0.0 % | 0.929 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| rr-1024 | messages_per_s | 146102 | 146763 | +0.5 % | 0.994 .. 1.026 | 6 % (floor (no measured spread)) | within |
| rr-1024 | cpu_ns_per_unit | 19335 | 19272 | -0.3 % | 0.993 .. 1.004 | 6 % (floor (no measured spread)) | within |
| rr-1024 | rtt_p99_us | 9437 | 9437 | +0.0 % | 0.900 .. 1.111 | 12.5 % (floor (no measured spread)) | within |
| rr-1024 | rtt_p999_us | 11534 | 11534 | +0.0 % | 0.923 .. 1.100 | 12.5 % (floor (no measured spread)) | within |
| rr-4096 | messages_per_s | 144346 | 144832 | +0.3 % | 0.996 .. 1.018 | 6 % (floor (no measured spread)) | within |
| rr-4096 | cpu_ns_per_unit | 19610 | 19601 | -0.0 % | 0.987 .. 1.002 | 6 % (floor (no measured spread)) | within |
| rr-4096 | rtt_p99_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| rr-4096 | rtt_p999_us | 37749 | 37749 | +0.0 % | 0.980 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| loss-1 | messages_per_s | 10686 | 10767 | +0.8 % | 0.987 .. 1.012 | 6 % (floor (no measured spread)) | within |
| loss-1 | cpu_ns_per_unit | 48262 | 46683 | -3.3 % | 0.883 .. 0.998 | 6 % (floor (no measured spread)) | within |
| loss-1 | rtt_p99_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| loss-1 | rtt_p999_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| oneway-4k | messages_per_s | 277059 | 277809 | +0.3 % | 0.985 .. 1.010 | 6 % (floor (no measured spread)) | within |
| oneway-4k | cpu_ns_per_unit | 9518 | 9496 | -0.2 % | 0.992 .. 1.004 | 6 % (floor (no measured spread)) | within |
| peers-16 | messages_per_s | 311047 | 289491 | -6.9 % | 0.737 .. 1.048 | 6 % (floor (no measured spread)) | worse, beyond 6 % |
| peers-16 | cpu_ns_per_unit | 13910 | 14172 | +1.9 % | 0.965 .. 1.047 | 6 % (floor (no measured spread)) | within |
| mixed | messages_per_s | 24495 | 25271 | +3.2 % | 0.923 .. 1.141 | 6 % (floor (no measured spread)) | within |
| mixed | cpu_ns_per_unit | 38058 | 37712 | -0.9 % | 0.871 .. 1.076 | 6 % (floor (no measured spread)) | within |
| mixed | rtt_p99_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| mixed | rtt_p999_us | 37749 | 37749 | +0.0 % | 0.889 .. 1.063 | 12.5 % (floor (no measured spread)) | within |
| rr-16k | messages_per_s | 28552 | 28313 | -0.8 % | 0.976 .. 1.005 | 6 % (floor (no measured spread)) | within |
| rr-16k | cpu_ns_per_unit | 64248 | 65261 | +1.6 % | 1.003 .. 1.027 | 6 % (floor (no measured spread)) | within |
| rr-16k | rtt_p99_us | 3408 | 3408 | +0.0 % | 1.000 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| rr-16k | rtt_p999_us | 3932 | 3932 | +0.0 % | 1.000 .. 1.000 | 12.5 % (floor (no measured spread)) | within |
| bulk-1m | payload_gbytes_per_s | 1.777 | 1.774 | -0.1 % | 0.991 .. 1.006 | 5 % (floor (no measured spread)) | within |
| bulk-1m | cpu_ns_per_unit | 1717395 | 1712646 | -0.3 % | 0.986 .. 1.004 | 5 % (floor (no measured spread)) | within |
