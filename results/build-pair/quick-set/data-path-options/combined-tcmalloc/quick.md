# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=send_wait=gather_after_round;payload_pool_bytes=268435456;peer_traffic_counters=false;receive_clock=call mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 103.4, 91.5, 116.1, 103.5, 91.2, 91.3 | AC on, profile performance, governor performance x8, load 3.59/3.73/3.73 | AC on, profile performance, governor performance x8, load 4.58/4.3/3.98 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/combined-tcmalloc/bench-release --rounds 6 --out runs/options/combined-tcmalloc --no-build --only rr-1024,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 211966 | 218566 | +3.1 % | 1.023 .. 1.035 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13198 | 12612 | -4.4 % | 0.951 .. 0.957 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 6816 | 6291 | -7.7 % | 0.923 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7340 | -6.7 % | 0.875 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 372175 | 387342 | +4.1 % | 1.036 .. 1.043 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6519 | 6297 | -3.4 % | 0.963 .. 0.968 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 361466 | 409279 | +13.2 % | 0.980 .. 1.175 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9753 | 8921 | -8.5 % | 0.862 .. 0.961 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1060573 | 1217092 | +14.8 % | 1.135 .. 1.159 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2619 | 2290 | -12.5 % | 0.866 .. 0.880 | 11.7 % (measured spread) | better, beyond 11.7 % |
| rr-1024-consume | messages_per_s | 546694 | 630461 | +15.3 % | 1.146 .. 1.169 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 5966 | 5175 | -13.3 % | 0.857 .. 0.874 | 8.5 % (measured spread) | better, beyond 8.5 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 2 | excluded: verdict_failed: bounded_memory |
| peers-16 | b | 5 | excluded: verdict_failed: bounded_memory |
| peers-16 | a | 6 | excluded: verdict_failed: bounded_memory |
