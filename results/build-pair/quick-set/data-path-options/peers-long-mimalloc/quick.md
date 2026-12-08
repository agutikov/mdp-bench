# Quick set: A/B

A: mdp=ac86b82c7210 bench=9fe28770a939
B: mdp=ac86b82c7210 bench=9fe28770a939 mdp_options=allocator=mimalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 92.1, 89, 84.4, 80, 93.5, 98.6 | AC on, profile performance, governor performance x8, load 4.85/6.34/5.77 | AC on, profile performance, governor performance x8, load 5.53/6.36/6.08 |

    run_benchmarks.sh quick build/sides/closing/mdp-bench/build/bench-release build/sides/closing-mimalloc/mdp-bench/build/bench-release --rounds 6 --out runs/options/peers-long-mimalloc --no-build --set tools/bench/quick_peers_long.toml

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 388503 | 406154 | +4.5 % | 1.014 .. 1.079 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 9527 | 8944 | -6.1 % | 0.924 .. 0.960 | 17.6 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | b | 6 | excluded: verdict_failed: bounded_memory |
