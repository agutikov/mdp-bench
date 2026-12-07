# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=d6072f6664c8 bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 47.9, 43.2, 47.6, 79.2, 47.7, 47.3 | AC on, profile performance, governor performance x8, load 2.6/3.63/3.88 | AC on, profile performance, governor performance x8, load 5.64/5.08/4.45 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/payload-tcmalloc/bench-release --no-build --rounds 6 --only mixed,peers-16 --out runs/quick-alloc-tcmalloc-again

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 321394 | 359884 | +12.0 % | 0.959 .. 1.245 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 12162 | 11103 | -8.7 % | 0.907 .. 0.958 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 56288 | 57923 | +2.9 % | 0.780 .. 1.108 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 27250 | 26475 | -2.8 % | 0.904 .. 1.152 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 33554 | +0.0 % | 0.937 .. 9.846 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 3 | excluded: placement: Cpus_allowed_list differs from 0,2,4,6,8,10,12,14: {'req16': '16'} |
