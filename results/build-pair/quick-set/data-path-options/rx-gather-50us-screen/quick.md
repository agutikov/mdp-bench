# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=50us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 126.2, 138.9, 126 | AC on, profile performance, governor performance x8, load 4.09/3.6/3.56 | AC on, profile performance, governor performance x8, load 3.47/3.72/3.66 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-50us/bench-release --rounds 3 --out runs/options/rx-gather-50us-screen --no-build --only rr-1,rr-64,rr-1024,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 29135 | 29045 | -0.3 % | 0.995 .. 1.002 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60236 | 60354 | +0.2 % | 1.002 .. 1.007 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 0.889 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 120775 | 125285 | +3.7 % | 1.025 .. 1.040 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14772 | 14555 | -1.5 % | 0.981 .. 0.998 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 720.9 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 202852 | 202648 | -0.1 % | 0.997 .. 1.000 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13652 | 13787 | +1.0 % | 1.006 .. 1.013 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 7340 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 8389 | +6.7 % | 1.000 .. 1.067 | 47.2 % (measured spread) | within |
| oneway-4k | messages_per_s | 348083 | 357073 | +2.6 % | 1.022 .. 1.031 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6786 | 6728 | -0.9 % | 0.988 .. 0.993 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 353475 | 355916 | +0.7 % | 0.939 .. 1.055 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10186 | 10105 | -0.8 % | 0.983 .. 1.019 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 940427 | 826580 | -12.1 % | 0.853 .. 0.896 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2851 | 2841 | -0.4 % | 0.981 .. 1.002 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 493706 | 459552 | -6.9 % | 0.922 .. 0.940 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6463 | 6652 | +2.9 % | 1.020 .. 1.037 | 8.5 % (measured spread) | within |
