# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=send_wait=gather_after_round;payload_pool_bytes=268435456;peer_traffic_counters=false;receive_clock=call

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 91.4, 103.4, 91.8, 103.6, 103.4, 92 | AC on, profile performance, governor performance x8, load 3.26/3.27/3.25 | AC on, profile performance, governor performance x8, load 3.84/3.6/3.47 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/combined/bench-release --rounds 6 --out runs/options/combined --no-build --only rr-1024,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 212022 | 214926 | +1.4 % | 1.006 .. 1.026 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13207 | 12747 | -3.5 % | 0.961 .. 0.968 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 6816 | 6816 | +0.0 % | 0.923 .. 1.083 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 372653 | 379560 | +1.9 % | 1.016 .. 1.023 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6517 | 6360 | -2.4 % | 0.972 .. 0.978 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 387983 | 355643 | -8.3 % | 0.828 .. 0.968 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9868 | 9181 | -7.0 % | 0.883 .. 0.981 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1061880 | 1150245 | +8.3 % | 1.066 .. 1.087 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2610 | 2365 | -9.4 % | 0.901 .. 0.911 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 538832 | 609721 | +13.2 % | 1.115 .. 1.142 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1024-consume | cpu_ns_per_unit | 6010 | 5319 | -11.5 % | 0.876 .. 0.894 | 8.5 % (measured spread) | better, beyond 8.5 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 1 | excluded: verdict_failed: bounded_memory |
