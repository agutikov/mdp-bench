# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=jemalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 106.1, 104.9, 105.1 | AC on, profile performance, governor performance x8, load 2.6/3/3.35 | AC on, profile performance, governor performance x8, load 3.48/3.17/3.3 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/jemalloc/mdp-bench/build/bench-release --rounds 3 --out runs/options/jemalloc-screen --no-build --only rr-1024,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 202326 | 201531 | -0.4 % | 0.992 .. 0.996 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13719 | 13746 | +0.2 % | 1.002 .. 1.006 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 0.929 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 8389 | +6.7 % | 1.000 .. 1.067 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 347343 | 354212 | +2.0 % | 1.015 .. 1.020 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6799 | 6750 | -0.7 % | 0.993 .. 0.997 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 384495 | 424706 | +10.5 % | 1.105 .. 1.105 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10128 | 10104 | -0.2 % | 0.989 .. 0.989 | 17.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.847 | 1.849 | +0.1 % | 1.000 .. 1.008 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1417355 | 1412362 | -0.4 % | 0.996 .. 0.997 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 936809 | 952287 | +1.7 % | 1.011 .. 1.036 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2872 | 2876 | +0.1 % | 0.993 .. 1.008 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 490726 | 504040 | +2.7 % | 1.022 .. 1.028 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6503 | 6417 | -1.3 % | 0.985 .. 0.997 | 8.5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 2 | excluded: verdict_failed: bounded_memory |
| peers-16 | b | 3 | excluded: verdict_failed: bounded_memory |
