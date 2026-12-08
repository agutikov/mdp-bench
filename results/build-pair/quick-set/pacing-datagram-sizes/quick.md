# Quick set: A/B

A: mdp=7196924bec80 bench=74d85b6eb10f
B: mdp=d069d0143186 bench=0166d0293303

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 85.3, 85.4, 85.4, 85.4, 85.3, 85.4 | AC on, profile performance, governor performance x4, load 3.75/4.17/4.35 | AC on, profile performance, governor performance x4, load 4.03/4.14/4.23 |

    run_benchmarks.sh quick <repo>/build/sides/pacing-before/mdp-bench/build/bench-release <repo>/build/sides/pacing-after/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/quick-pacing-sizes --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 875351 | 871234 | -0.5 % | 0.982 .. 1.010 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3044 | 3043 | -0.0 % | 0.987 .. 1.006 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1190997 | 1218232 | +2.3 % | 0.986 .. 1.060 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2310 | 2289 | -0.9 % | 0.979 .. 1.007 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 538435 | 535916 | -0.5 % | 0.991 .. 0.998 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6064 | 6095 | +0.5 % | 1.003 .. 1.009 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.909 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.923 .. 1.000 | 50 % (measured spread) | within |
| oneway-8k | messages_per_s | 204569 | 204227 | -0.2 % | 0.996 .. 1.007 | 6 % (measured spread) | within |
| oneway-8k | cpu_ns_per_unit | 11442 | 11493 | +0.4 % | 0.998 .. 1.007 | 6 % (measured spread) | within |
| oneway-8k-consume | messages_per_s | 799434 | 810423 | +1.4 % | 0.991 .. 1.030 | 54.5 % (measured spread) | within |
| oneway-8k-consume | cpu_ns_per_unit | 3522 | 3500 | -0.6 % | 0.977 .. 1.010 | 24.8 % (measured spread) | within |
| rr-8k | messages_per_s | 111633 | 111492 | -0.1 % | 0.993 .. 1.016 | 6 % (measured spread) | within |
| rr-8k | cpu_ns_per_unit | 23406 | 23448 | +0.2 % | 0.992 .. 1.007 | 6 % (measured spread) | within |
| rr-8k | rtt_p99_us | 6816 | 6816 | +0.0 % | 0.923 .. 1.083 | 16.7 % (measured spread) | within |
| rr-8k | rtt_p999_us | 7340 | 7819 | +6.5 % | 0.933 .. 1.071 | 64.3 % (measured spread) | within |
