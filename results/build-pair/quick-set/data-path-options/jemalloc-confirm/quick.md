# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=jemalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 105.8, 117.6, 117.6, 105.1, 106, 106 | AC on, profile performance, governor performance x8, load 5.48/4.3/4.05 | AC on, profile performance, governor performance x8, load 3.04/3.67/3.95 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/jemalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/jemalloc-confirm --no-build --only rr-1024,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 200241 | 200150 | -0.0 % | 0.993 .. 1.008 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13849 | 13874 | +0.2 % | 0.998 .. 1.005 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 0.937 .. 1.067 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 343137 | 350433 | +2.1 % | 1.017 .. 1.027 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6870 | 6851 | -0.3 % | 0.992 .. 0.995 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 363596 | 378488 | +4.1 % | 0.982 .. 1.070 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10470 | 10285 | -1.8 % | 0.943 .. 1.020 | 17.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.844 | 1.849 | +0.3 % | 1.002 .. 1.011 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1418550 | 1413223 | -0.4 % | 0.994 .. 0.997 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 935584 | 948870 | +1.4 % | 1.010 .. 1.030 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2876 | 2888 | +0.4 % | 0.995 .. 1.008 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 489542 | 505003 | +3.2 % | 1.024 .. 1.041 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6510 | 6388 | -1.9 % | 0.979 .. 0.993 | 8.5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| oneway-4k | b | 4 | excluded: noisy_neighbour: other work used 38% of the run's CPUs before the start (limit 20%) |
| peers-16 | b | 6 | excluded: verdict_failed: bounded_memory |
