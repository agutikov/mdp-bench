# Quick set: A/B

A: mdp=0ac2bcaf1bb3 bench=b015935d7625
B: mdp=0d739065e037 bench=b015935d7625

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 25.9, 25.9, 25.8, 25.9, 25.9, 25.9 | AC on, profile performance, governor performance x4, load 4.96/5.31/5.96 | AC on, profile performance, governor performance x4, load 5.24/5.18/5.81 |

    run_benchmarks.sh quick build/sides/rx-before/mdp-bench/build/bench-release build/sides/rx-after/mdp-bench/build/bench-release --no-build --rounds 6 --only oneway-4k-consume,rr-1024-consume --out runs/quick-rx-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 1142050 | 1171298 | +2.6 % | 0.736 .. 1.178 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2882 | 2273 | -21.1 % | 0.745 .. 0.903 | 11.7 % (measured spread) | better, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 530956 | 620602 | +16.9 % | 1.118 .. 1.196 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 5814 | 4788 | -17.7 % | 0.766 .. 0.835 | 8.5 % (measured spread) | better, beyond 8.5 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| rr-1024-consume | b | 4 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| rr-1024-consume | a | 6 | excluded: noisy_neighbour: other work used 27% of the run's CPUs before the start (limit 20%) |
| rr-1024-consume | b | 6 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
