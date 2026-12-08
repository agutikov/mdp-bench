# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 90.5, 93.6, 104.2, 103.3, 103.9, 90.9 | AC on, profile performance, governor performance x8, load 3.68/3.64/3.52 | AC on, profile performance, governor performance x8, load 3.62/3.85/3.76 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/final-tcmalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/final-tcmalloc --no-build --only rr-1024,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 211926 | 219818 | +3.7 % | 1.033 .. 1.042 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13214 | 12734 | -3.6 % | 0.960 .. 0.967 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 6816 | 6291 | -7.7 % | 0.846 .. 0.923 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7340 | -6.7 % | 0.933 .. 1.071 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 371942 | 388873 | +4.6 % | 1.038 .. 1.049 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6530 | 6357 | -2.7 % | 0.971 .. 0.978 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 359694 | 389382 | +8.3 % | 0.973 .. 1.204 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9768 | 9201 | -5.8 % | 0.927 .. 0.992 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1056263 | 1189488 | +12.6 % | 1.100 .. 1.146 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2626 | 2398 | -8.7 % | 0.905 .. 0.932 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 542973 | 612758 | +12.9 % | 1.114 .. 1.140 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 5972 | 5356 | -10.3 % | 0.891 .. 0.908 | 8.5 % (measured spread) | better, beyond 8.5 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 2 | excluded: verdict_failed: bounded_memory |
