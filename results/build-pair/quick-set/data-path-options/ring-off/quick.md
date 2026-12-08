# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false mdp_options=sender_window=ring

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.2, 43.3, 43.3 | AC on, profile performance, governor performance x4, load 2.98/3.49/3.52 | AC on, profile performance, governor performance x4, load 3.21/3.45/3.5 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-ring/bench-release --rounds 3 --out runs/options/ring-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195738 | 203685 | +4.1 % | 1.034 .. 1.045 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15265 | 14826 | -2.9 % | 0.970 .. 0.972 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7340 | -6.7 % | 0.867 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9366 | 8389 | -10.4 % | 0.896 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 486670 | 540961 | +11.2 % | 1.031 .. 1.200 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4191 | 4152 | -0.9 % | 0.972 .. 1.007 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 375384 | 383509 | +2.2 % | 1.019 .. 1.029 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7925 | 7579 | -4.4 % | 0.950 .. 0.960 | 8.5 % (measured spread) | within |
