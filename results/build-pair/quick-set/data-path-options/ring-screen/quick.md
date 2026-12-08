# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=sender_window=ring

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 141.9, 141.4, 141.8 | AC on, profile performance, governor performance x8, load 3.4/3.77/3.64 | AC on, profile performance, governor performance x8, load 4.29/3.84/3.67 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/ring/mdp-bench/build/bench-release --rounds 3 --out runs/options/ring-screen --no-build --only rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-64 | messages_per_s | 122292 | 123582 | +1.1 % | 0.993 .. 1.018 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14585 | 14220 | -2.5 % | 0.966 .. 0.996 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 720.9 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 202177 | 212570 | +5.1 % | 1.042 .. 1.054 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13718 | 13183 | -3.9 % | 0.959 .. 0.965 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6816 | -7.1 % | 0.857 .. 0.929 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 7864 | -6.3 % | 0.937 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 200054 | 208943 | +4.4 % | 1.041 .. 1.050 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13853 | 13385 | -3.4 % | 0.965 .. 0.969 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 23069 | 23069 | +0.0 % | 0.909 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24920 | 23069 | -7.4 % | 0.917 .. 0.939 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15018 | 15137 | +0.8 % | 1.000 .. 1.019 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 34958 | 34418 | -1.5 % | 0.972 .. 1.026 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 347541 | 372160 | +7.1 % | 1.071 .. 1.076 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 6798 | 6518 | -4.1 % | 0.955 .. 0.963 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 374808 | 359542 | -4.1 % | 0.937 .. 0.969 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10557 | 9892 | -6.3 % | 0.942 .. 0.956 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 945024 | 1061308 | +12.3 % | 1.108 .. 1.130 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2858 | 2620 | -8.3 % | 0.914 .. 0.918 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 490609 | 542901 | +10.7 % | 1.095 .. 1.112 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6496 | 5981 | -7.9 % | 0.920 .. 0.933 | 8.5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | a | 1 | excluded: verdict_failed: bounded_memory |
