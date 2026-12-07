# Quick set: A/B

A: mdp=c0e21d622570 bench=d0026b9205fb
B: mdp=c0e21d622570 bench=d0026b9205fb

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 85.1, 85.3, 85, 85.1, 85.1, 85 | AC on, profile performance, governor performance x4, load 0.45/0.61/0.91 | AC on, profile performance, governor performance x4, load 3.81/2.98/1.98 |

    run_benchmarks.sh quick build/sides/s18-before/mdp-bench/build/bench-release build/sides/s18-before/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/s18-sizes-self --set tools/bench/quick_datagram_sizes.toml

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 578249 | 579535 | +0.2 % | 0.995 .. 1.010 | 6 % (floor (no measured spread)) | within |
| oneway-1k | cpu_ns_per_unit | 3979 | 3980 | +0.0 % | 0.994 .. 1.003 | 6 % (floor (no measured spread)) | within |
| oneway-1k-consume | messages_per_s | 607285 | 604759 | -0.4 % | 0.981 .. 1.001 | 6 % (floor (no measured spread)) | within |
| oneway-1k-consume | cpu_ns_per_unit | 3469 | 3464 | -0.1 % | 0.988 .. 1.009 | 6 % (floor (no measured spread)) | within |
| rr-1k | messages_per_s | 384601 | 385492 | +0.2 % | 0.991 .. 1.007 | 6 % (floor (no measured spread)) | within |
| rr-1k | cpu_ns_per_unit | 7626 | 7617 | -0.1 % | 0.995 .. 1.002 | 6 % (floor (no measured spread)) | within |
| rr-1k | rtt_p99_us | 3932 | 3932 | +0.0 % | 0.937 .. 1.067 | 12.5 % (floor (no measured spread)) | within |
| rr-1k | rtt_p999_us | 4719 | 4719 | +0.0 % | 0.900 .. 1.111 | 12.5 % (floor (no measured spread)) | within |
| oneway-8k | messages_per_s | 200710 | 201347 | +0.3 % | 0.997 .. 1.015 | 6 % (floor (no measured spread)) | within |
| oneway-8k | cpu_ns_per_unit | 13028 | 13029 | +0.0 % | 0.998 .. 1.001 | 6 % (floor (no measured spread)) | within |
| oneway-8k-consume | messages_per_s | 350376 | 334551 | -4.5 % | 0.907 .. 1.180 | 6 % (floor (no measured spread)) | within |
| oneway-8k-consume | cpu_ns_per_unit | 5288 | 5336 | +0.9 % | 0.894 .. 1.018 | 6 % (floor (no measured spread)) | within |
| rr-8k | messages_per_s | 107505 | 107761 | +0.2 % | 1.001 .. 1.008 | 6 % (floor (no measured spread)) | within |
| rr-8k | cpu_ns_per_unit | 25513 | 25686 | +0.7 % | 1.000 .. 1.015 | 6 % (floor (no measured spread)) | within |
| rr-8k | rtt_p99_us | 6816 | 6816 | +0.0 % | 1.000 .. 1.083 | 12.5 % (floor (no measured spread)) | within |
| rr-8k | rtt_p999_us | 7864 | 7864 | +0.0 % | 0.750 .. 1.071 | 12.5 % (floor (no measured spread)) | within |
