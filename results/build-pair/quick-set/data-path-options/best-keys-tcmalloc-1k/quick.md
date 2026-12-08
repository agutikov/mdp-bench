# Quick set: A/B

A: mdp=ac86b82c7210 bench=9fe28770a939
B: mdp=ac86b82c7210 bench=9fe28770a939 config=send_wait=gather_after_round;peer_traffic_counters=false;receive_clock=call mdp_options=allocator=tcmalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43.1, 43.1, 43.1, 43.1, 43.1, 43.1 | AC on, profile performance, governor performance x4, load 2.82/4.21/5.22 | AC on, profile performance, governor performance x4, load 3.94/3.95/4.86 |

    run_benchmarks.sh quick build/sides/closing/mdp-bench/build/bench-release build/sides/best-keys-tcmalloc/bench-release --rounds 6 --out runs/options/best-keys-tcmalloc-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 877169 | 1002192 | +14.3 % | 1.131 .. 1.166 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3047 | 2553 | -16.2 % | 0.826 .. 0.846 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1185341 | 1413278 | +19.2 % | 1.163 .. 1.219 | 11.2 % (measured spread) | better, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2312 | 1806 | -21.9 % | 0.770 .. 0.788 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | messages_per_s | 542410 | 617842 | +13.9 % | 1.131 .. 1.142 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | cpu_ns_per_unit | 6027 | 5302 | -12.0 % | 0.872 .. 0.884 | 6 % (measured spread) | better, beyond 6 % |
| rr-1k | rtt_p99_us | 2621 | 2359 | -10.0 % | 0.900 .. 0.900 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 2884 | -8.3 % | 0.917 .. 1.000 | 50 % (measured spread) | within |
