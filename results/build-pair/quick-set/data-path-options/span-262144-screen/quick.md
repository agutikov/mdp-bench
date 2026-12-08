# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=max_enqueued_packets=262144

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 25.8, 25.8, 25.8 | AC on, profile performance, governor performance x4, load 6.15/5.13/4.45 | AC on, profile performance, governor performance x4, load 4.83/4.96/4.45 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/span-262144/bench-release --rounds 3 --out runs/options/span-262144-screen --no-build --only oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 915128 | 916554 | +0.2 % | 0.995 .. 1.017 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2918 | 2918 | +0.0 % | 0.994 .. 1.004 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 478476 | 477497 | -0.2 % | 0.990 .. 1.013 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6621 | 6635 | +0.2 % | 0.993 .. 1.005 | 8.5 % (measured spread) | within |
