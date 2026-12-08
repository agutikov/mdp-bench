# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=max_enqueued_packets=524288

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 25.8, 25.8, 25.8 | AC on, profile performance, governor performance x4, load 4.03/4.54/4.36 | AC on, profile performance, governor performance x4, load 4.39/4.49/4.35 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/span-524288/bench-release --rounds 3 --out runs/options/span-524288-screen --no-build --only oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-4k-consume | messages_per_s | 920694 | 918123 | -0.3 % | 0.993 .. 0.997 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2904 | 2935 | +1.1 % | 0.998 .. 1.013 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 476958 | 473258 | -0.8 % | 0.988 .. 1.004 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6638 | 6705 | +1.0 % | 0.999 .. 1.014 | 8.5 % (measured spread) | within |
