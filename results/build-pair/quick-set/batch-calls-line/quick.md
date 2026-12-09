# Quick set: A/B

A: mdp=79ab59a56463 bench=dd9c3c8f8bcf
B: mdp=79ab59a56463 bench=dd9c3c8f8bcf

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 25.9, 26, 26, 25.9, 25.9, 25.9 | AC on, profile performance, governor performance x4, load 1.72/2.55/4.31 | AC on, profile performance, governor performance x4, load 3.41/3.09/4.25 |

    run_benchmarks.sh quick build/sides/after/mdp-bench/build/bench-release build/sides/after/mdp-bench/build/bench-release --no-build --rounds 6 --set tools/bench/quick_batch.toml --out runs/quick-batch-line

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k-consume-calls | messages_per_s | 3041414 | 3030255 | -0.4 % | 0.933 .. 1.049 | 6 % (floor (no measured spread)) | within |
| oneway-1k-consume-calls | cpu_ns_per_unit | 1186 | 1183 | -0.3 % | 0.956 .. 1.046 | 6 % (floor (no measured spread)) | within |
| oneway-1k-consume-batch | messages_per_s | 3649063 | 3652421 | +0.1 % | 0.995 .. 1.013 | 6 % (floor (no measured spread)) | within |
| oneway-1k-consume-batch | cpu_ns_per_unit | 1066 | 1065 | -0.1 % | 0.993 .. 1.008 | 6 % (floor (no measured spread)) | within |
