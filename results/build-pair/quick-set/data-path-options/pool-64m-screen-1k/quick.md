# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=payload_pool_bytes=67108864

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 42.9, 42.9, 42.9 | AC on, profile performance, governor performance x4, load 3.82/4.43/4.52 | AC on, profile performance, governor performance x4, load 3.74/4.23/4.43 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pool-64m/bench-release --rounds 3 --out runs/options/pool-64m-screen-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 756735 | 782909 | +3.5 % | 1.033 .. 1.038 | 6 % (measured spread) | within |
| oneway-1k | cpu_ns_per_unit | 3333 | 3141 | -5.8 % | 0.939 .. 0.942 | 6 % (measured spread) | within |
| oneway-1k-consume | messages_per_s | 1059556 | 1134759 | +7.1 % | 1.065 .. 1.078 | 11.2 % (measured spread) | within |
| oneway-1k-consume | cpu_ns_per_unit | 2581 | 2365 | -8.4 % | 0.915 .. 0.917 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 488322 | 506194 | +3.7 % | 1.027 .. 1.047 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6560 | 6243 | -4.8 % | 0.950 .. 0.955 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2884 | 2884 | +0.0 % | 1.000 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3408 | 3670 | +7.7 % | 1.000 .. 1.385 | 50 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| oneway-1k-consume | a | 2 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
