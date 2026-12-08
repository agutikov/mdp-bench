# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_from_payload=true

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 138.5, 139.2, 152 | AC on, profile performance, governor performance x8, load 2.54/3.01/3.28 | AC on, profile performance, governor performance x8, load 4.16/4.02/3.69 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/from-payload/bench-release --rounds 3 --out runs/options/from-payload-screen --no-build --only rr-1024,rr-16k,mixed,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 202300 | 201979 | -0.2 % | 0.997 .. 0.998 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13705 | 13606 | -0.7 % | 0.992 .. 0.994 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 8389 | +6.7 % | 0.937 .. 1.067 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 347472 | 346105 | -0.4 % | 0.990 .. 0.998 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6799 | 6825 | +0.4 % | 1.003 .. 1.007 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 352396 | 358187 | +1.6 % | 0.750 .. 1.045 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10359 | 10436 | +0.7 % | 0.998 .. 1.123 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 63845 | 62885 | -1.5 % | 0.950 .. 1.061 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 24220 | 24193 | -0.1 % | 0.965 .. 1.084 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 33554 | +0.0 % | 0.937 .. 1.067 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 55069 | 55149 | +0.1 % | 0.999 .. 1.011 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 48993 | 48145 | -1.7 % | 0.980 .. 0.986 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1704 | 1704 | +0.0 % | 1.000 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2097 | 2097 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.84 | 1.845 | +0.3 % | 0.999 .. 1.003 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1415014 | 1402905 | -0.9 % | 0.991 .. 0.993 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 943510 | 967968 | +2.6 % | 1.014 .. 1.029 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2855 | 2783 | -2.5 % | 0.971 .. 0.977 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 490669 | 488986 | -0.3 % | 0.991 .. 0.999 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6503 | 6501 | -0.0 % | 0.997 .. 1.007 | 8.5 % (measured spread) | within |
