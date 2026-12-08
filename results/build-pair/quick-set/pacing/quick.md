# Quick set: A/B

A: mdp=7196924bec80 bench=74d85b6eb10f
B: mdp=d069d0143186 bench=0166d0293303

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 190.4, 189.4, 189.3, 190, 189.5, 190.5 | AC on, profile performance, governor performance x8, load 2.73/4.28/5.11 | AC on, profile performance, governor performance x8, load 3.75/4.17/4.35 |

    run_benchmarks.sh quick <repo>/build/sides/pacing-before/mdp-bench/build/bench-release <repo>/build/sides/pacing-after/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/quick-pacing

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29074 | 29034 | -0.1 % | 0.993 .. 1.022 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 59984 | 60021 | +0.1 % | 0.994 .. 1.007 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 0.818 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 122987 | 122991 | +0.0 % | 0.981 .. 1.022 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14243 | 14312 | +0.5 % | 0.975 .. 1.013 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 720.9 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.083 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 211748 | 211263 | -0.2 % | 0.993 .. 1.002 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13227 | 13265 | +0.3 % | 0.997 .. 1.011 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 6816 | 6816 | +0.0 % | 1.000 .. 1.077 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7864 | +0.0 % | 1.000 .. 1.067 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 208367 | 208374 | +0.0 % | 0.996 .. 1.006 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13389 | 13428 | +0.3 % | 0.999 .. 1.010 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 0.997 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 23069 | 23069 | +0.0 % | 0.997 .. 1.084 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15230 | 118544 | +678.4 % | 7.533 .. 7.860 | 14.3 % (measured spread) | better, beyond 14.3 % |
| loss-1 | cpu_ns_per_unit | 33932 | 15120 | -55.4 % | 0.427 .. 0.457 | 23.1 % (measured spread) | better, beyond 23.1 % |
| loss-1 | rtt_p99_us | 201327 | 1311 | -99.3 % | 0.007 .. 0.007 | 12.5 % (measured spread) | better, beyond 12.5 % |
| loss-1 | rtt_p999_us | 201327 | 1638 | -99.2 % | 0.008 .. 0.008 | 12.5 % (measured spread) | better, beyond 12.5 % |
| oneway-4k | messages_per_s | 369615 | 368219 | -0.4 % | 0.991 .. 0.999 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6527 | 6572 | +0.7 % | 1.004 .. 1.011 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 405696 | 404072 | -0.4 % | 0.932 .. 1.202 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9789 | 9148 | -6.5 % | 0.923 .. 0.947 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 67170 | 60310 | -10.2 % | 0.774 .. 1.098 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 22849 | 24836 | +8.7 % | 0.939 .. 1.239 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 17826 | 33554 | +88.2 % | 0.937 .. 12.000 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 54649 | 54597 | -0.1 % | 0.971 .. 1.027 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 48925 | 48774 | -0.3 % | 0.975 .. 1.024 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1704 | 1704 | +0.0 % | 1.000 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2097 | 2097 | +0.0 % | 0.889 .. 1.125 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.84 | 1.841 | +0.1 % | 0.998 .. 1.001 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1420161 | 1418407 | -0.1 % | 0.995 .. 1.002 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1042234 | 1072912 | +2.9 % | 1.013 .. 1.046 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2668 | 2640 | -1.1 % | 0.977 .. 1.002 | 11.7 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | a | 2 | excluded: verdict_failed: bounded_memory |
| peers-16 | a | 3 | excluded: placement: Cpus_allowed_list differs from 0,2,4,6,8,10,12,14: {'req16': '16'} |
