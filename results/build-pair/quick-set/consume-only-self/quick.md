# Quick set: A/B

A: mdp=3c08667c8b4c bench=c9866f0106a2
B: mdp=3c08667c8b4c bench=c9866f0106a2

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 227.6, 227.4, 211.1, 227.8, 227.5, 208.7 | AC on, profile performance, governor performance x8, load 3.02/2.81/3.42 | AC on, profile performance, governor performance x8, load 4.27/3.4/3.26 |

    run_benchmarks.sh quick <repo>/build/sides/consume-unoptimized/mdp-bench/build/bench-release <repo>/build/sides/consume-unoptimized/mdp-bench/build/bench-release --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --rounds 6 --no-build --out runs/quick-consume-self-1

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 753.4 | 750.6 | -0.4 % | 0.946 .. 1.033 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 220857 | 217594 | -1.5 % | 0.968 .. 1.020 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 2621 | 2600 | -0.8 % | 0.900 .. 1.098 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 29060 | 29153 | +0.3 % | 0.988 .. 1.012 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 29068 | 29174 | +0.4 % | 0.986 .. 1.023 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 3408 | 3408 | +0.0 % | 0.991 .. 1.083 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 148354 | 148222 | -0.1 % | 0.996 .. 1.004 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 19117 | 19114 | -0.0 % | 0.998 .. 1.003 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 9437 | 9437 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 10486 | 10970 | +4.6 % | 0.993 .. 1.100 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 146561 | 146651 | +0.1 % | 0.993 .. 1.004 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 19385 | 19417 | +0.2 % | 0.998 .. 1.003 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 32506 | 33554 | +3.2 % | 0.937 .. 1.067 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 34599 | 37749 | +9.1 % | 0.924 .. 5.778 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 10700 | 10715 | +0.1 % | 0.994 .. 1.015 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 46640 | 47309 | +1.4 % | 0.955 .. 1.046 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 281244 | 281874 | +0.2 % | 0.995 .. 1.019 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 9426 | 9414 | -0.1 % | 0.992 .. 1.005 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 304580 | 316104 | +3.8 % | 1.013 .. 1.111 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 13575 | 13746 | +1.3 % | 0.967 .. 1.055 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 18856 | 19082 | +1.2 % | 0.955 .. 1.109 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 58950 | 58006 | -1.6 % | 0.890 .. 1.063 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 37749 | 37749 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 41943 | 40877 | -2.5 % | 0.900 .. 1.100 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 28652 | 28812 | +0.6 % | 0.994 .. 1.017 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 64161 | 64025 | -0.2 % | 0.984 .. 1.005 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 3408 | 3408 | +0.0 % | 0.923 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 3670 | 3932 | +7.1 % | 0.933 .. 1.071 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.809 | 1.804 | -0.3 % | 0.987 .. 1.011 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1685226 | 1687799 | +0.2 % | 0.996 .. 1.004 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 330307 | 329892 | -0.1 % | 0.989 .. 1.002 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 5844 | 5860 | +0.3 % | 0.985 .. 1.007 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 215803 | 214759 | -0.5 % | 0.987 .. 1.003 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 12149 | 12136 | -0.1 % | 0.994 .. 1.001 | 6 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | a | 1 | excluded: verdict_failed: bounded_memory |
