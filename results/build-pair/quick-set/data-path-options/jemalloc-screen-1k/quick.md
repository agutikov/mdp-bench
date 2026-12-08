# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=jemalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43, 42.8, 42.9 | AC on, profile performance, governor performance x4, load 3.48/3.17/3.3 | AC on, profile performance, governor performance x4, load 4.92/3.7/3.47 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/jemalloc/mdp-bench/build/bench-release --rounds 3 --out runs/options/jemalloc-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 758524 | 849507 | +12.0 % | 1.112 .. 1.124 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3333 | 2986 | -10.4 % | 0.897 .. 0.904 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1061626 | 1224701 | +15.4 % | 1.135 .. 1.154 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2603 | 2233 | -14.2 % | 0.857 .. 0.862 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 488065 | 512144 | +4.9 % | 1.041 .. 1.071 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6596 | 6171 | -6.4 % | 0.929 .. 0.945 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.909 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3408 | +0.0 % | 0.722 .. 1.250 | 50 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| oneway-1k | b | 1 | excluded: noisy_neighbour: other work used 21% of the run's CPUs before the start (limit 20%) |
