# Quick set: A/B

A: mdp=49e69350413f bench=9fe28770a939
B: mdp=49e69350413f bench=9fe28770a939 config=payload_pool_bytes=268435456

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 220.7, 209.3, 220.8, 208.4, 221.2, 208.4 | AC on, profile performance, governor performance x8, load 3.23/3.46/3.59 | AC on, profile performance, governor performance x8, load 3.49/3.32/3.33 |

    run_benchmarks.sh quick build/sides/final/mdp-bench/build/bench-release build/sides/on-ring-pool/bench-release --rounds 6 --out runs/options/on-ring-pool-all --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29164 | 29526 | +1.2 % | 1.009 .. 1.028 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 59893 | 59411 | -0.8 % | 0.982 .. 0.996 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 32.77 | -11.1 % | 0.889 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 122792 | 125858 | +2.5 % | 1.011 .. 1.033 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14276 | 13865 | -2.9 % | 0.956 .. 0.980 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 720.9 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 211514 | 214155 | +1.2 % | 1.005 .. 1.020 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13220 | 13024 | -1.5 % | 0.983 .. 0.988 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 6816 | 6816 | +0.0 % | 0.923 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 7864 | +0.0 % | 0.933 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 208942 | 208896 | -0.0 % | 0.996 .. 1.003 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13364 | 13245 | -0.9 % | 0.989 .. 0.993 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 0.997 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 23069 | 23069 | +0.0 % | 0.988 .. 1.000 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15277 | 15467 | +1.2 % | 0.967 .. 1.024 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 34193 | 34093 | -0.3 % | 0.964 .. 1.018 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 371856 | 379654 | +2.1 % | 1.018 .. 1.025 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6526 | 6445 | -1.2 % | 0.984 .. 0.988 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 395327 | 351585 | -11.1 % | 0.862 .. 0.999 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9785 | 10018 | +2.4 % | 0.975 .. 1.034 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 61706 | 66253 | +7.4 % | 0.880 .. 1.170 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 24661 | 22874 | -7.2 % | 0.866 .. 1.110 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 32506 | -3.1 % | 0.109 .. 9.143 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 55800 | 56178 | +0.7 % | 0.996 .. 1.013 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 48028 | 47430 | -1.2 % | 0.968 .. 1.005 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1704 | 1704 | +0.0 % | 1.000 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2097 | 1966 | -6.3 % | 0.937 .. 1.067 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.839 | 1.836 | -0.2 % | 0.995 .. 0.999 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1416242 | 1420517 | +0.3 % | 1.001 .. 1.004 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1059795 | 1100660 | +3.9 % | 1.018 .. 1.066 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2612 | 2502 | -4.2 % | 0.951 .. 0.976 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 543463 | 576817 | +6.1 % | 1.028 .. 1.066 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 5999 | 5680 | -5.3 % | 0.942 .. 0.971 | 8.5 % (measured spread) | within |
