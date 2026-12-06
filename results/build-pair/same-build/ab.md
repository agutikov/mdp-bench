# A/B take: runs/ab-same-build

A: mdp=3c08667c8b4c bench=aef5362c5f4d
B: mdp=3c08667c8b4c bench=aef5362c5f4d

Delta: the median of B's counted runs over A's, minus one. Pair ratios: the least and the largest B/A within a pair. Bound: the noise bound of `noise.json` (the state of its takes: orientation only), not less than 12.5 % for a round-trip percentile. Primary metric: messages_per_s of class reqresp, messages_per_s of class iops, payload_gbytes_per_s of class bulk.

## Takes

| take | pairs | before | after |
| --- | --- | --- | --- |
| 1 | 15 | AC on, profile performance, governor powersave x4, load 1.54/1.25/0.96 | AC on, profile performance, governor powersave x4, load 2.52/1.81/1.28 |
| 2 | 10 | AC on, profile performance, governor powersave x4, load 2.52/1.81/1.28 | AC on, profile performance, governor powersave x4, load 2.96/2.43/1.65 |
| 3 | 5 | AC on, profile performance, governor powersave x4, load 2.96/2.43/1.65 | AC on, profile performance, governor powersave x4, load 3.06/2.87/2.04 |
| 4 | 5 | AC on, profile performance, governor powersave x8, load 3.06/2.87/2.04 | AC on, profile performance, governor powersave x8, load 32.71/21.87/10.47 |
| 5 | 5 | AC on, profile performance, governor powersave x4, load 32.71/21.87/10.47 | AC on, profile performance, governor powersave x4, load 5.37/15.09/9.32 |
| 6 | 5 | AC on, profile performance, governor powersave x8, load 11.24/19.63/14.91 | AC on, profile performance, governor powersave x8, load 6.5/13.63/13.4 |

    tools/bench/run.py reqresp_outstanding_mtu9000 --only value=1,64,1024 --ab build/sides/reference/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-same-build --no-build
    tools/bench/run.py msgsize_iops --only value=64B,1KiB --ab build/sides/reference/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-same-build --no-build
    tools/bench/run.py msgsize_bulk --only value=1MiB --ab build/sides/reference/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-same-build --no-build
    tools/bench/run.py peers_iops --only value=64 --ab build/sides/reference/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-same-build --no-build
    tools/bench/run.py reqresp_loss --only value=1 --ab build/sides/reference/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-same-build --no-build
    tools/bench/run.py peers_iops --only value=16 --ab build/sides/reference/mdp-bench/build/bench-release build/sides/reference/mdp-bench/build/bench-release --runs-dir runs/ab-same-build --no-build

**Orientation only**: governor is powersave on the run's CPUs, not performance.

## Summary

9 points: primary metric within the bound at 7, outside at 1, no judgement at 1; 1 lines of other metrics outside their bounds; 10 runs left out; 0 verdicts that failed on one side only.

## Primary metric outside its bound

* peers_iops 16 messages_per_s: -6.6 % (bound 6 %), worse; not beyond the keep threshold 12 % (orientation only)

## Other metrics outside their bounds

* peers_iops 16 payload_gbytes_per_s: -6.6 % (bound 6 %), worse; not beyond the keep threshold 12 % (orientation only)

## No judgement

* peers_iops 64: no counted run on side a and b

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | bound | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| msgsize_bulk 1MiB | messages_per_s | 729.2 | 729.5 | +0.0 % | 1.000 .. 1.004 | 5 % | within |
| msgsize_bulk 1MiB | payload_gbytes_per_s | 0.7646 | 0.7649 | +0.0 % | 1.000 .. 1.004 | 5 % | within |
| msgsize_bulk 1MiB | cpu_ns_per_unit | 2995620 | 2996280 | +0.0 % | 0.996 .. 1.002 | 5 % | within |
| msgsize_bulk 1MiB | cpu_ns_per_byte | 2.857 | 2.857 | +0.0 % | 0.996 .. 1.002 | 5 % | within |
| msgsize_iops 64B | messages_per_s | 414614 | 415698 | +0.3 % | 0.995 .. 1.003 | 6 % | within |
| msgsize_iops 64B | payload_gbytes_per_s | 0.02654 | 0.0266 | +0.3 % | 0.995 .. 1.003 | 6 % | within |
| msgsize_iops 64B | cpu_ns_per_unit | 4970 | 4962 | -0.2 % | 0.996 .. 1.006 | 6 % | within |
| msgsize_iops 64B | cpu_ns_per_byte | 77.65 | 77.53 | -0.2 % | 0.996 .. 1.006 | 6 % | within |
| msgsize_iops 1KiB | messages_per_s | 328166 | 340618 | +3.8 % | 0.996 .. 1.042 | 9 % | within |
| msgsize_iops 1KiB | payload_gbytes_per_s | 0.336 | 0.3488 | +3.8 % | 0.996 .. 1.042 | 9 % | within |
| msgsize_iops 1KiB | cpu_ns_per_unit | 6427 | 6399 | -0.4 % | 0.989 .. 1.005 | 9 % | within |
| msgsize_iops 1KiB | cpu_ns_per_byte | 6.276 | 6.249 | -0.4 % | 0.989 .. 1.005 | 9 % | within |
| peers_iops 16 | messages_per_s | 383451 | 358275 | -6.6 % | 0.838 .. 1.097 | 6 % | worse; not beyond the keep threshold 12 % (orientation only) |
| peers_iops 16 | payload_gbytes_per_s | 0.3927 | 0.3669 | -6.6 % | 0.838 .. 1.097 | 6 % | worse; not beyond the keep threshold 12 % (orientation only) |
| peers_iops 16 | cpu_ns_per_unit | 8635 | 8635 | -0.0 % | 0.945 .. 1.056 | 6 % | within |
| peers_iops 16 | cpu_ns_per_byte | 8.433 | 8.432 | -0.0 % | 0.945 .. 1.056 | 6 % | within |
| reqresp_loss 1 | messages_per_s | 10884 | 10839 | -0.4 % | 0.979 .. 1.009 | 6 % | within |
| reqresp_loss 1 | payload_gbytes_per_s | 0.04458 | 0.0444 | -0.4 % | 0.979 .. 1.009 | 6 % | within |
| reqresp_loss 1 | rtt_p50_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_loss 1 | rtt_p99_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_loss 1 | rtt_p999_us | 218104 | 218104 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_loss 1 | cpu_ns_per_unit | 47754 | 48556 | +1.7 % | 0.996 .. 1.044 | 6 % | within |
| reqresp_loss 1 | cpu_ns_per_byte | 11.66 | 11.85 | +1.7 % | 0.996 .. 1.044 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | messages_per_s | 740 | 739.2 | -0.1 % | 0.973 .. 1.036 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | payload_gbytes_per_s | 0.003031 | 0.003028 | -0.1 % | 0.973 .. 1.036 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | rtt_p50_us | 1180 | 1180 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | rtt_p99_us | 2359 | 2359 | +0.0 % | 1.000 .. 1.038 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | rtt_p999_us | 2359 | 2621 | +11.1 % | 1.000 .. 1.154 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | cpu_ns_per_unit | 213468 | 216081 | +1.2 % | 0.962 .. 1.040 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | cpu_ns_per_byte | 52.12 | 52.75 | +1.2 % | 0.962 .. 1.040 | 6 % | within |
| reqresp_outstanding_mtu9000 64 | messages_per_s | 28295 | 28401 | +0.4 % | 0.997 .. 1.008 | 6 % | within |
| reqresp_outstanding_mtu9000 64 | payload_gbytes_per_s | 0.1159 | 0.1163 | +0.4 % | 0.997 .. 1.008 | 6 % | within |
| reqresp_outstanding_mtu9000 64 | rtt_p50_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 64 | rtt_p99_us | 3146 | 3146 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 64 | rtt_p999_us | 3408 | 3408 | +0.0 % | 0.923 .. 1.083 | 12.5 % | within |
| reqresp_outstanding_mtu9000 64 | cpu_ns_per_unit | 28668 | 28751 | +0.3 % | 0.998 .. 1.018 | 6 % | within |
| reqresp_outstanding_mtu9000 64 | cpu_ns_per_byte | 6.999 | 7.019 | +0.3 % | 0.998 .. 1.018 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | messages_per_s | 145325 | 145331 | +0.0 % | 0.998 .. 1.003 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | payload_gbytes_per_s | 0.5952 | 0.5953 | +0.0 % | 0.998 .. 1.003 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p50_us | 6816 | 6816 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p99_us | 9437 | 9437 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p999_us | 10486 | 10486 | +0.0 % | 0.909 .. 1.098 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | cpu_ns_per_unit | 19306 | 19304 | -0.0 % | 0.999 .. 1.002 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | cpu_ns_per_byte | 4.713 | 4.713 | -0.0 % | 0.999 .. 1.002 | 6 % | within |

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
