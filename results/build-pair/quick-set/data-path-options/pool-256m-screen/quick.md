# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=payload_pool_bytes=268435456

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 122.3, 123, 134.9 | AC on, profile performance, governor performance x8, load 4.73/4.54/4.39 | AC on, profile performance, governor performance x8, load 4.46/4.72/4.57 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pool-256m/bench-release --rounds 3 --out runs/options/pool-256m-screen --no-build --only rr-1024,rr-4096,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 200544 | 203140 | +1.3 % | 1.012 .. 1.016 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13828 | 13644 | -1.3 % | 0.986 .. 0.987 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 1.000 .. 1.067 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 198050 | 197969 | -0.0 % | 0.996 .. 1.004 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13985 | 13878 | -0.8 % | 0.988 .. 0.994 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 0.917 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 25166 | 24806 | -1.4 % | 0.910 .. 0.988 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 342677 | 353122 | +3.0 % | 1.029 .. 1.030 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6869 | 6784 | -1.2 % | 0.988 .. 0.989 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 350356 | 394255 | +12.5 % | 0.991 .. 1.192 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10719 | 10116 | -5.6 % | 0.933 .. 0.984 | 17.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.833 | 1.826 | -0.4 % | 0.993 .. 1.000 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1429982 | 1435447 | +0.4 % | 1.001 .. 1.010 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 889398 | 909945 | +2.3 % | 0.996 .. 1.106 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2944 | 2844 | -3.4 % | 0.923 .. 0.966 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 473587 | 496574 | +4.9 % | 1.043 .. 1.067 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6720 | 6435 | -4.2 % | 0.958 .. 0.960 | 8.5 % (measured spread) | within |
