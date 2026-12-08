# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=peer_traffic_counters=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 91.2, 103.4, 103.5 | AC on, profile performance, governor performance x8, load 3.37/3.68/3.64 | AC on, profile performance, governor performance x8, load 3.99/3.79/3.68 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/no-peer-counters/bench-release --rounds 3 --out runs/options/no-peer-counters-screen --no-build --only rr-1024,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 202076 | 202693 | +0.3 % | 0.998 .. 1.006 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13706 | 13579 | -0.9 % | 0.991 .. 0.993 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 1.000 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 347976 | 347819 | -0.0 % | 0.995 .. 1.006 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6792 | 6733 | -0.9 % | 0.989 .. 0.991 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 359857 | 352832 | -2.0 % | 0.980 .. 0.988 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10242 | 10278 | +0.3 % | 0.950 .. 1.030 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 948052 | 963212 | +1.6 % | 1.010 .. 1.020 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2866 | 2764 | -3.6 % | 0.958 .. 0.964 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 492625 | 507389 | +3.0 % | 1.016 .. 1.034 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6444 | 6280 | -2.5 % | 0.970 .. 0.981 | 8.5 % (measured spread) | within |
