# Quick set: A/B

A: mdp=04382f4fd489 bench=8e4f9d8ed32d
B: mdp=e05920a06da3 bench=8e4f9d8ed32d

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 4 | 84.7, 86.4, 81.2, 78.2 | AC on, profile performance, governor performance x8, load 2.29/4.77/4.46 | AC on, profile performance, governor performance x8, load 7.62/6.73/5.44 |

    run_benchmarks.sh quick build/sides/s18-gso-final/mdp-bench/build/bench-release build/sides/s18-gro/mdp-bench/build/bench-release --set tools/bench/quick_peers_long.toml --no-build --rounds 4 --out runs/s18-gro-peers-30s

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| peers-16 | messages_per_s | 387157 | 384227 | -0.8 % | 0.942 .. 1.062 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10084 | 9872 | -2.1 % | 0.952 .. 1.050 | 17.6 % (measured spread) | within |
