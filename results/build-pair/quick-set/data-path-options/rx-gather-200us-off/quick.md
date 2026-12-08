# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=200us;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.4, 43.2, 43 | AC on, profile performance, governor performance x4, load 3.2/3.53/3.5 | AC on, profile performance, governor performance x4, load 4.7/3.9/3.63 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-rx-gather-200us/bench-release --rounds 3 --out runs/options/rx-gather-200us-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195705 | 197042 | +0.7 % | 1.004 .. 1.008 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15251 | 15015 | -1.5 % | 0.985 .. 0.986 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7340 | -6.7 % | 0.933 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 8389 | -11.1 % | 0.889 .. 1.000 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 486504 | 622146 | +27.9 % | 1.259 .. 1.303 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4162 | 3736 | -10.2 % | 0.898 .. 0.904 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 373891 | 351788 | -5.9 % | 0.931 .. 0.951 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7912 | 7838 | -0.9 % | 0.984 .. 0.999 | 8.5 % (measured spread) | within |
