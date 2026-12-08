# Quick set: A/B

A: mdp=0ac2bcaf1bb3 bench=b015935d7625
B: mdp=0d739065e037 bench=b015935d7625

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 85.4, 85.4, 85.6, 85.7, 85.6, 85.7 | AC on, profile performance, governor performance x4, load 4.72/6.08/6.61 | AC on, profile performance, governor performance x4, load 4.96/5.31/5.96 |

    run_benchmarks.sh quick build/sides/rx-before/mdp-bench/build/bench-release build/sides/rx-after/mdp-bench/build/bench-release --no-build --rounds 6 --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --out runs/quick-rx-sizes

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 847814 | 1166684 | +37.6 % | 1.311 .. 1.470 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3468 | 3256 | -6.1 % | 0.822 .. 1.014 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1556733 | 2585290 | +66.1 % | 1.606 .. 1.636 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2162 | 1424 | -34.1 % | 0.618 .. 0.661 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 492574 | 647169 | +31.4 % | 1.255 .. 1.330 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6236 | 5235 | -16.0 % | 0.834 .. 0.849 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 3146 | 2621 | -16.7 % | 0.750 .. 0.833 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3670 | 3146 | -14.3 % | 0.800 .. 0.929 | 50 % (measured spread) | within |
| oneway-8k | messages_per_s | 200831 | 206258 | +2.7 % | 1.011 .. 1.030 | 6 % (measured spread) | within |
| oneway-8k | cpu_ns_per_unit | 17362 | 16757 | -3.5 % | 0.894 .. 0.979 | 6 % (measured spread) | within |
| oneway-8k-consume | messages_per_s | 755944 | 636561 | -15.8 % | 0.805 .. 0.894 | 54.5 % (measured spread) | within |
| oneway-8k-consume | cpu_ns_per_unit | 4382 | 3867 | -11.8 % | 0.873 .. 0.890 | 24.8 % (measured spread) | within |
| rr-8k | messages_per_s | 109658 | 107164 | -2.3 % | 0.975 .. 1.008 | 6 % (measured spread) | within |
| rr-8k | cpu_ns_per_unit | 29394 | 30717 | +4.5 % | 0.928 .. 1.095 | 6 % (measured spread) | within |
| rr-8k | rtt_p99_us | 6816 | 6291 | -7.7 % | 0.857 .. 1.000 | 16.7 % (measured spread) | within |
| rr-8k | rtt_p999_us | 8389 | 7864 | -6.3 % | 0.875 .. 1.000 | 64.3 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| oneway-1k | a | 1 | excluded: noisy_neighbour: other work used 26% of the run's CPUs before the start (limit 20%) |
| oneway-1k-consume | b | 1 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-1k-consume | a | 2 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-1k-consume | b | 2 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-1k-consume | a | 4 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-1k-consume | b | 6 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| rr-1k | a | 1 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| rr-1k | b | 6 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-8k | b | 1 | excluded: noisy_neighbour: other work used 26% of the run's CPUs before the start (limit 20%) |
| oneway-8k | b | 5 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-8k-consume | a | 1 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-8k-consume | a | 2 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| rr-8k | b | 1 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| rr-8k | a | 3 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
