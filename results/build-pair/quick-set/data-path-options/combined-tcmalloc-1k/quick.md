# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=send_wait=gather_after_round;payload_pool_bytes=268435456;peer_traffic_counters=false;receive_clock=call mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43.2, 43.1, 43.1, 43.1, 43.1, 43.1 | AC on, profile performance, governor performance x4, load 4.58/4.3/3.98 | AC on, profile performance, governor performance x4, load 3.8/3.86/3.87 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/combined-tcmalloc/bench-release --rounds 6 --out runs/options/combined-tcmalloc-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 881178 | 1008202 | +14.4 % | 1.135 .. 1.154 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3080 | 2590 | -15.9 % | 0.833 .. 0.847 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1228688 | 1408794 | +14.7 % | 1.134 .. 1.155 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2255 | 1806 | -19.9 % | 0.799 .. 0.809 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 539585 | 606435 | +12.4 % | 1.118 .. 1.129 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6092 | 5371 | -11.8 % | 0.874 .. 0.886 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 0.900 .. 1.000 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 2884 | -8.3 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
