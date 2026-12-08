# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=payload_pool_bytes=67108864

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 122.3, 122.7, 135.4 | AC on, profile performance, governor performance x8, load 4.28/4.55/4.53 | AC on, profile performance, governor performance x8, load 3.82/4.43/4.52 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pool-64m/bench-release --rounds 3 --out runs/options/pool-64m-screen --no-build --only rr-1024,rr-4096,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 198794 | 202690 | +2.0 % | 1.013 .. 1.021 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13901 | 13706 | -1.4 % | 0.981 .. 0.987 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 8389 | +0.0 % | 0.889 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 194219 | 197673 | +1.8 % | 1.004 .. 1.158 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 14334 | 13940 | -2.7 % | 0.896 .. 0.984 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 27263 | 23069 | -15.4 % | 0.750 .. 0.917 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 27263 | 25166 | -7.7 % | 0.759 .. 1.000 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 342170 | 350775 | +2.5 % | 1.020 .. 1.039 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6900 | 6815 | -1.2 % | 0.973 .. 0.993 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 355071 | 354613 | -0.1 % | 0.999 .. 1.058 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10452 | 10440 | -0.1 % | 0.960 .. 0.999 | 17.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.84 | 1.834 | -0.3 % | 0.974 .. 0.999 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1427098 | 1431850 | +0.3 % | 1.001 .. 1.013 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 915735 | 901044 | -1.6 % | 0.984 .. 0.988 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2916 | 2838 | -2.7 % | 0.968 .. 0.975 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 475309 | 503355 | +5.9 % | 1.059 .. 1.074 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6685 | 6341 | -5.1 % | 0.944 .. 0.955 | 8.5 % (measured spread) | within |
