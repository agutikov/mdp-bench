# Quick set: A/B

A: mdp=c0e21d622570 bench=d0026b9205fb
B: mdp=e86f29e8608b bench=c5cc50745379

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 16.8, 16.9, 16.8, 16.7, 16.8, 16.7 | AC on, profile performance, governor performance x4, load 1.65/0.84/0.7 | AC on, profile performance, governor performance x4, load 3.15/1.58/0.98 |

    run_benchmarks.sh quick build/sides/s18-before/mdp-bench/build/bench-release build/sides/s18-head/mdp-bench/build/bench-release --no-build --only mixed --rounds 6 --out runs/s18-gso-mixed-alone

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| mixed | messages_per_s | 61088 | 40523 | -33.7 % | 0.619 .. 0.861 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 25598 | 33513 | +30.9 % | 1.129 .. 1.389 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 32506 | 33554 | +3.2 % | 1.000 .. 6.400 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 37749 | +12.5 % | 1.000 .. 1.125 | 40 % (measured spread) | within |
