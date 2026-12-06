# A/B take: runs/ab-same-build-again

A: mdp=3c08667c8b4c bench=aef5362c5f4d
B: mdp=3c08667c8b4c bench=aef5362c5f4d

Delta: the median of B's counted runs over A's, minus one. Pair ratios: the least and the largest B/A within a pair. Bound: the noise bound of `noise.json` (the state of its takes: orientation only), not less than 12.5 % for a round-trip percentile. Primary metric: messages_per_s of class reqresp, messages_per_s of class iops, payload_gbytes_per_s of class bulk.

## Takes

| take | pairs | before | after |
| --- | --- | --- | --- |
| 1 | 5 | AC on, profile performance, governor powersave x8, load 3.98/9.26/11.72 | AC on, profile performance, governor powersave x8, load 4.72/7.52/10.66 |

    tools/bench/run.py peers_iops --only value=16 --ab build/sides/reference/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-same-build-again --no-build

**Orientation only**: governor is powersave on the run's CPUs, not performance.

## Summary

1 points: primary metric within the bound at 1, outside at 0, no judgement at 0; 0 lines of other metrics outside their bounds; 0 runs left out; 0 verdicts that failed on one side only.

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | bound | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers_iops 16 | messages_per_s | 376045 | 372958 | -0.8 % | 0.931 .. 1.080 | 6 % | within |
| peers_iops 16 | payload_gbytes_per_s | 0.3851 | 0.3819 | -0.8 % | 0.931 .. 1.080 | 6 % | within |
| peers_iops 16 | cpu_ns_per_unit | 8544 | 8654 | +1.3 % | 0.981 .. 1.034 | 6 % | within |
| peers_iops 16 | cpu_ns_per_byte | 8.343 | 8.451 | +1.3 % | 0.981 .. 1.034 | 6 % | within |
