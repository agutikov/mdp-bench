# Quick set: A/B

A: mdp=aea5661c966d bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.4, 59.6, 59.4, 59.8, 59.5, 59.5 | AC on, profile performance, governor performance x4, load 4.54/3.95/4.02 | AC on, profile performance, governor performance x4, load 4.1/4.09/4.08 |

    run_benchmarks.sh quick build/sides/window-after/mdp-bench/build/bench-release build/sides/s17-a-hb20/bench-release --no-build --only oneway-4k-consume,oneway-4k,rr-1024-consume,rr-1024 --rounds 6 --out runs/s17-k-a-hb20

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195856 | 195356 | -0.3 % | 0.992 .. 1.004 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15134 | 15142 | +0.1 % | 0.998 .. 1.005 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 1.000 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 1.000 .. 1.125 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 334615 | 336475 | +0.6 % | 0.959 .. 1.039 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8064 | 8106 | +0.5 % | 0.996 .. 1.018 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 359891 | 346534 | -3.7 % | 0.906 .. 0.980 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4472 | 4361 | -2.5 % | 0.941 .. 1.003 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 359418 | 358266 | -0.3 % | 0.958 .. 1.032 | 6 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7766 | 7826 | +0.8 % | 0.999 .. 1.016 | 6 % (measured spread) | within |
