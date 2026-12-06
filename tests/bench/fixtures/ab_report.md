# A/B take: take

A: mdp=aaaaaaaaaaaa bench=cccccccccccc
B: mdp=bbbbbbbbbbbb bench=cccccccccccc

Delta: the median of B's counted runs over A's, minus one. Pair ratios: the least and the largest B/A within a pair. Bound: the noise bound of `noise.json` (the state of its takes: synthetic), not less than 12.5 % for a round-trip percentile. Primary metric: messages_per_s of class reqresp, messages_per_s of class iops, payload_gbytes_per_s of class bulk.

## Takes

| take | pairs | before | after |
| --- | --- | --- | --- |
| 1 | 15 | AC on, profile performance, governor powersave x4, load 0.2/0.5/0.9 | AC on, profile performance, governor powersave x4, load 0.2/0.5/0.9 |

    tools/bench/run.py msgsize_iops --ab A B --runs-dir take

**Orientation only**: governor is powersave on the run's CPUs, not performance.

## Summary

3 points: primary metric within the bound at 1, outside at 2, no judgement at 0; 2 lines of other metrics outside their bounds; 1 runs left out; 1 verdicts that failed on one side only.

## Primary metric outside its bound

* msgsize_iops 64B messages_per_s: +7.5 % (bound 6 %), better; not beyond the keep threshold 12 % (orientation only)
* reqresp_outstanding_mtu9000 1 messages_per_s: -16.7 % (bound 6 %), worse; beyond the keep threshold 12 % (orientation only)

## Other metrics outside their bounds

* msgsize_iops 64B payload_gbytes_per_s: +7.5 % (bound 6 %), better; not beyond the keep threshold 12 % (orientation only)
* reqresp_outstanding_mtu9000 1 payload_gbytes_per_s: -16.7 % (bound 6 %), worse; beyond the keep threshold 12 % (orientation only)

## Verdicts that failed on one side only

* reqresp_outstanding_mtu9000 1: integrity fails on side b only

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | bound | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| msgsize_iops 64B | messages_per_s | 400000 | 430000 | +7.5 % | 1.071 .. 1.079 | 6 % | better; not beyond the keep threshold 12 % (orientation only) |
| msgsize_iops 64B | payload_gbytes_per_s | 0.0256 | 0.02752 | +7.5 % | 1.071 .. 1.079 | 6 % | better; not beyond the keep threshold 12 % (orientation only) |
| msgsize_iops 64B | cpu_ns_per_unit | 8000 | 8000 | +0.0 % | 1.000 .. 1.000 | 6 % | within |
| msgsize_iops 64B | cpu_ns_per_byte | 125 | 125 | +0.0 % | 1.000 .. 1.000 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | messages_per_s | 60000 | 50000 | -16.7 % | 0.833 .. 0.833 | 6 % | worse; beyond the keep threshold 12 % (orientation only) |
| reqresp_outstanding_mtu9000 1 | payload_gbytes_per_s | 0.2458 | 0.2048 | -16.7 % | 0.833 .. 0.833 | 6 % | worse; beyond the keep threshold 12 % (orientation only) |
| reqresp_outstanding_mtu9000 1 | rtt_p50_us | 5000 | 5000 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | rtt_p99_us | 64 | 64 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | rtt_p999_us | 20000 | 20000 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1 | cpu_ns_per_unit | 8000 | 8000 | +0.0 % | 1.000 .. 1.000 | 6 % | within |
| reqresp_outstanding_mtu9000 1 | cpu_ns_per_byte | 1.953 | 1.953 | +0.0 % | 1.000 .. 1.000 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | messages_per_s | 60000 | 60000 | +0.0 % | 1.000 .. 1.000 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | payload_gbytes_per_s | 0.2458 | 0.2458 | +0.0 % | 1.000 .. 1.000 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p50_us | 5000 | 5000 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p99_us | 9437 | 10486 | +11.1 % | 1.000 .. 1.111 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | rtt_p999_us | 20000 | 20000 | +0.0 % | 1.000 .. 1.000 | 12.5 % | within |
| reqresp_outstanding_mtu9000 1024 | cpu_ns_per_unit | 8000 | 8000 | +0.0 % | 1.000 .. 1.000 | 6 % | within |
| reqresp_outstanding_mtu9000 1024 | cpu_ns_per_byte | 1.953 | 1.953 | +0.0 % | 1.000 .. 1.000 | 6 % | within |

## Runs left out

| point | side | repeat | why |
| --- | --- | --- | --- |
| reqresp_outstanding_mtu9000 1 | b | 3 | excluded: verdict_failed: integrity |
