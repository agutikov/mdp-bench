# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=allocator=mimalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 105.3, 117.2, 104.9 | AC on, profile performance, governor performance x8, load 4.6/4.52/3.99 | AC on, profile performance, governor performance x8, load 4.93/4.67/4.23 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/mimalloc/mdp-bench/build/bench-release --rounds 3 --out runs/options/mimalloc-screen --no-build --only rr-1024,bulk-1m,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 200669 | 203241 | +1.3 % | 1.013 .. 1.014 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13839 | 13652 | -1.3 % | 0.984 .. 0.988 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 0.929 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 7864 | -6.3 % | 0.937 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 344515 | 359102 | +4.2 % | 1.042 .. 1.050 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6872 | 6683 | -2.8 % | 0.972 .. 0.974 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 357411 | 355581 | -0.5 % | 0.942 .. 0.995 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10401 | 10810 | +3.9 % | 0.990 .. 1.214 | 17.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.837 | 1.849 | +0.7 % | 1.004 .. 1.007 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1427618 | 1425469 | -0.2 % | 0.993 .. 0.998 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 907714 | 935993 | +3.1 % | 1.023 .. 1.053 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2949 | 2808 | -4.8 % | 0.947 .. 0.967 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 479446 | 508382 | +6.0 % | 1.060 .. 1.084 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6632 | 6353 | -4.2 % | 0.935 .. 0.961 | 8.5 % (measured spread) | within |
