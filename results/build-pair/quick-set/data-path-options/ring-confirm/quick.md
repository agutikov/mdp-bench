# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 mdp_options=sender_window=ring

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 208.3, 207.8, 207.4, 207, 208.3, 232.9 | AC on, profile performance, governor performance x8, load 2.89/4/4.35 | AC on, profile performance, governor performance x8, load 4.49/3.8/3.89 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/ring/mdp-bench/build/bench-release --rounds 6 --out runs/options/ring-confirm --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28379 | 28559 | +0.6 % | 1.001 .. 1.010 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 61237 | 60875 | -0.6 % | 0.990 .. 0.997 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 40.96 | 40.96 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 120771 | 121964 | +1.0 % | 0.997 .. 1.053 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 14866 | 14398 | -3.2 % | 0.945 .. 0.978 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 720.9 | -8.3 % | 0.611 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 1081 | 1245 | +15.2 % | 0.417 .. 1.200 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 200579 | 210498 | +4.9 % | 1.039 .. 1.053 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13838 | 13329 | -3.7 % | 0.962 .. 0.971 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7340 | 6816 | -7.1 % | 0.867 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 8389 | 7864 | -6.3 % | 0.937 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 198044 | 206764 | +4.4 % | 1.041 .. 1.048 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 14031 | 13549 | -3.4 % | 0.955 .. 0.968 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 24117 | 23069 | -4.3 % | 0.917 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 25872 | 23757 | -8.2 % | 0.868 .. 1.000 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15165 | 15236 | +0.5 % | 0.985 .. 1.022 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 34544 | 34470 | -0.2 % | 0.956 .. 1.017 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 342501 | 366834 | +7.1 % | 1.028 .. 1.079 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 6883 | 6585 | -4.3 % | 0.956 .. 0.995 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 352776 | 363456 | +3.0 % | 0.969 .. 1.147 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10605 | 10116 | -4.6 % | 0.946 .. 0.978 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 64816 | 67075 | +3.5 % | 0.958 .. 1.229 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 23132 | 22757 | -1.6 % | 0.862 .. 1.020 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 17564 | 18088 | +3.0 % | 0.094 .. 9.231 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 33554 | 33554 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 54697 | 54651 | -0.1 % | 0.979 .. 1.029 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 48937 | 48768 | -0.3 % | 0.959 .. 1.008 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1769 | 1769 | +0.0 % | 1.000 .. 1.000 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2359 | 2228 | -5.6 % | 0.889 .. 1.111 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.84 | 1.839 | -0.0 % | 0.995 .. 1.004 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1423668 | 1423893 | +0.0 % | 0.996 .. 1.003 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 927187 | 1027448 | +10.8 % | 1.093 .. 1.139 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2893 | 2657 | -8.2 % | 0.912 .. 0.928 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 484718 | 524171 | +8.1 % | 1.086 .. 1.109 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6582 | 6166 | -6.3 % | 0.917 .. 0.937 | 8.5 % (measured spread) | within |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| peers-16 | a | 1 | excluded: verdict_failed: bounded_memory |
| rr-1024-consume | b | 6 | excluded: noisy_neighbour: other work used 33% of the run's CPUs before the start (limit 20%) |
