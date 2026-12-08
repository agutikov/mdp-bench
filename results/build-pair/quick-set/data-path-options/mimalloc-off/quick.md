# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false mdp_options=allocator=mimalloc

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.3, 43.3, 43.4 | AC on, profile performance, governor performance x4, load 2.78/3.4/3.55 | AC on, profile performance, governor performance x4, load 3.68/3.57/3.59 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-mimalloc/bench-release --rounds 3 --out runs/options/mimalloc-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195981 | 198739 | +1.4 % | 1.013 .. 1.021 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15239 | 15035 | -1.3 % | 0.986 .. 0.988 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 0.929 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 9437 | +12.5 % | 0.833 .. 1.125 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 492087 | 491626 | -0.1 % | 0.967 .. 1.104 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4207 | 3971 | -5.6 % | 0.942 .. 0.950 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 374874 | 391080 | +4.3 % | 1.031 .. 1.048 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7921 | 7576 | -4.4 % | 0.951 .. 0.962 | 8.5 % (measured spread) | within |
