# A/B take: runs/ab-peer-change

A: mdp=3c08667c8b4c bench=429a6f3c9538
B: mdp=3c08667c8b4c bench=aef5362c5f4d

Delta: the median of B's counted runs over A's, minus one. Pair ratios: the least and the largest B/A within a pair. Bound: the noise bound of `noise.json` (the state of its takes: orientation only), not less than 12.5 % for a round-trip percentile. Primary metric: messages_per_s of class reqresp, messages_per_s of class iops, payload_gbytes_per_s of class bulk.

## Takes

| take | pairs | before | after |
| --- | --- | --- | --- |
| 1 | 15 | AC on, profile performance, governor powersave x4, load 5.37/15.09/9.32 | AC on, profile performance, governor powersave x4, load 1.76/5.94/6.95 |
| 2 | 10 | AC on, profile performance, governor powersave x4, load 1.76/5.94/6.95 | AC on, profile performance, governor powersave x4, load 2.75/4.31/6.06 |
| 3 | 5 | AC on, profile performance, governor powersave x4, load 2.75/4.31/6.06 | AC on, profile performance, governor powersave x4, load 2.54/3.38/5.22 |
| 4 | 5 | AC on, profile performance, governor powersave x8, load 2.54/3.38/5.22 | AC on, profile performance, governor powersave x8, load 28.44/22.06/13.14 |
| 5 | 5 | AC on, profile performance, governor powersave x4, load 28.44/22.06/13.14 | AC on, profile performance, governor powersave x4, load 5.6/15.57/11.81 |
| 6 | 5 | AC on, profile performance, governor powersave x8, load 6.5/13.63/13.4 | AC on, profile performance, governor powersave x8, load 5.83/10.04/12.03 |

    tools/bench/run.py reqresp_outstanding_mtu9000 --only value=1,64,1024 --ab build/sides/old-peer/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-peer-change --no-build
    tools/bench/run.py msgsize_iops --only value=64B,1KiB --ab build/sides/old-peer/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-peer-change --no-build
    tools/bench/run.py msgsize_bulk --only value=1MiB --ab build/sides/old-peer/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-peer-change --no-build
    tools/bench/run.py peers_iops --only value=64 --ab build/sides/old-peer/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-peer-change --no-build
    tools/bench/run.py reqresp_loss --only value=1 --ab build/sides/old-peer/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-peer-change --no-build
    tools/bench/run.py peers_iops --only value=16 --ab build/sides/old-peer/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-peer-change --no-build

**Orientation only**: governor is powersave on the run's CPUs, not performance.

## Summary

9 points: primary metric within the bound at 8, outside at 0, no judgement at 1; 2 lines of other metrics outside their bounds; 10 runs left out; 0 verdicts that failed on one side only.

## Other metrics outside their bounds

* reqresp_outstanding_mtu9000 1 cpu_ns_per_unit: -6.6 % (bound 6 %), better; not beyond the keep threshold 12 % (orientation only)
* reqresp_outstanding_mtu9000 1 cpu_ns_per_byte: -6.6 % (bound 6 %), better; not beyond the keep threshold 12 % (orientation only)

## No judgement

* peers_iops 64: no counted run on side a and b

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | bound | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| msgsize_bulk 1MiB | messages_per_s | 719.7 | 727.9 | +1.1 % | 0.997 .. 1.024 | 5 % | within |
| msgsize_bulk 1MiB | payload_gbytes_per_s | 0.7547 | 0.7632 | +1.1 % | 0.997 .. 1.024 | 5 % | within |
| msgsize_bulk 1MiB | cpu_ns_per_unit | 3007180 | 2996161 | -0.4 % | 0.990 .. 1.005 | 5 % | within |
| msgsize_bulk 1MiB | cpu_ns_per_byte | 2.868 | 2.857 | -0.4 % | 0.990 .. 1.005 | 5 % | within |
| msgsize_iops 64B | messages_per_s | 415862 | 416497 | +0.2 % | 0.989 .. 1.006 | 6 % | within |
| msgsize_iops 64B | payload_gbytes_per_s | 0.02662 | 0.02666 | +0.2 % | 0.989 .. 1.006 | 6 % | within |
| msgsize_iops 64B | cpu_ns_per_unit | 5050 | 4954 | -1.9 % | 0.967 .. 0.987 | 6 % | within |
| msgsize_iops 64B | cpu_ns_per_byte | 78.9 | 77.41 | -1.9 % | 0.967 .. 0.987 | 6 % | within |
| msgsize_iops 1KiB | messages_per_s | 344633 | 341545 | -0.9 % | 0.952 .. 1.049 | 9 % | within |
| msgsize_iops 1KiB | payload_gbytes_per_s | 0.3529 | 0.3497 | -0.9 % | 0.952 .. 1.049 | 9 % | within |
| msgsize_iops 1KiB | cpu_ns_per_unit | 6499 | 6418 | -1.3 % | 0.974 .. 0.991 | 9 % | within |
| msgsize_iops 1KiB | cpu_ns_per_byte | 6.347 | 6.268 | -1.3 % | 0.974 .. 0.991 | 9 % | within |
| peers_iops 16 | messages_per_s | 363454 | 361614 | -0.5 % | 0.822 .. 1.048 | 6 % | within |
| peers_iops 16 | payload_gbytes_per_s | 0.3722 | 0.3703 | -0.5 % | 0.822 .. 1.048 | 6 % | within |
| peers_iops 16 | cpu_ns_per_unit | 8918 | 8802 | -1.3 % | 0.922 .. 1.049 | 6 % | within |
| peers_iops 16 | cpu_ns_per_byte | 8.709 | 8.596 | -1.3 % | 0.922 .. 1.049 | 6 % | within |
| reqresp_loss 1 | messages_per_s | 10905 | 10884 | -0.2 % | 0.988 .. 1.006 | 6 % | within |
| reqresp_loss 1 | payload_gbytes_per_s | 0.04467 | 0.04458 | -0.2 % | 0.988 .. 1.006 | 6 % | within |
| reqresp_loss 1 | rtt_p50_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_loss 1 | rtt_p99_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_loss 1 | rtt_p999_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_loss 1 | cpu_ns_per_unit | 47516 | 49581 | +4.3 % | 1.010 .. 1.064 | 6 % | within |
| reqresp_loss 1 | cpu_ns_per_byte | 11.6 | 12.1 | +4.3 % | 1.010 .. 1.064 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | messages_per_s | 745.8 | 751 | +0.7 % | 0.962 .. 1.023 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | payload_gbytes_per_s | 0.003055 | 0.003076 | +0.7 % | 0.962 .. 1.023 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | rtt_p50_us | 1180 | 1180 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | rtt_p99_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | rtt_p999_us | 2359 | 2621 | +11.1 % | 1.000 .. 1.207 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | cpu_ns_per_unit | 232637 | 217281 | -6.6 % | 0.915 .. 0.968 | 6 % | better; not beyond the keep threshold 12 % (orientation only) |
| reqresp_outstanding_mtu9000 1 | cpu_ns_per_byte | 56.8 | 53.05 | -6.6 % | 0.915 .. 0.968 | 6 % | better; not beyond the keep threshold 12 % (orientation only) |
| reqresp_outstanding_mtu9000 64 | messages_per_s | 28277 | 28414 | +0.5 % | 0.989 .. 1.013 | 6 % | within |
| reqresp_outstanding_mtu9000 64 | payload_gbytes_per_s | 0.1158 | 0.1164 | +0.5 % | 0.989 .. 1.013 | 6 % | within |
| reqresp_outstanding_mtu9000 64 | rtt_p50_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 64 | rtt_p99_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.091 | 12.5 % | within |
| reqresp_outstanding_mtu9000 64 | rtt_p999_us | 3146 | 3408 | +8.3 % | 1.000 .. 1.083 | 12.5 % | within |
| reqresp_outstanding_mtu9000 64 | cpu_ns_per_unit | 27994 | 28503 | +1.8 % | 1.011 .. 1.027 | 6 % | within |
| reqresp_outstanding_mtu9000 64 | cpu_ns_per_byte | 6.835 | 6.959 | +1.8 % | 1.011 .. 1.027 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | messages_per_s | 143718 | 145282 | +1.1 % | 1.004 .. 1.018 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | payload_gbytes_per_s | 0.5887 | 0.5951 | +1.1 % | 1.004 .. 1.018 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p50_us | 6816 | 6816 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p99_us | 9437 | 9437 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p999_us | 11534 | 11534 | +0.0 % | 0.909 .. 1.100 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | cpu_ns_per_unit | 19668 | 19337 | -1.7 % | 0.979 .. 0.986 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | cpu_ns_per_byte | 4.802 | 4.721 | -1.7 % | 0.979 .. 0.986 | 6 % | within |

## Runs left out

| point | side | repeat | why |
| --- | --- | --- | --- |
| peers_iops 64 | a | 1 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | b | 1 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | a | 2 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | b | 2 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | a | 3 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | b | 3 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | a | 4 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | b | 4 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | a | 5 | excluded: verdict_failed: bounded_memory |
| peers_iops 64 | b | 5 | excluded: verdict_failed: bounded_memory |
