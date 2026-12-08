# Quick set: A/B

A: mdp=0ac2bcaf1bb3 bench=b015935d7625
B: mdp=0d739065e037 bench=b015935d7625

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 184.1, 187.6, 190.2, 186, 187.5, 188.9 | AC on, profile performance, governor performance x8, load 2.49/5.24/7.13 | AC on, profile performance, governor performance x8, load 4.72/6.08/6.61 |

    run_benchmarks.sh quick build/sides/rx-before/mdp-bench/build/bench-release build/sides/rx-after/mdp-bench/build/bench-release --no-build --rounds 6 --out runs/quick-rx

## Worse beyond the threshold

* rr-1024 cpu_ns_per_unit: +6.3 % (threshold 6 %)
* loss-1 rtt_p999_us: +13.3 % (threshold 12.5 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 33499 | 34272 | +2.3 % | 0.990 .. 1.062 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 115503 | 112729 | -2.4 % | 0.948 .. 1.009 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 30.72 | 30.72 | +0.0 % | 0.937 .. 1.125 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 69.63 | 65.53 | -5.9 % | 0.889 .. 1.667 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 141854 | 157862 | +11.3 % | 1.090 .. 1.146 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 20984 | 19401 | -7.5 % | 0.931 .. 0.948 | 7.4 % (measured spread) | better, beyond 7.4 % |
| rr-64 | rtt_p99_us | 786.4 | 720.9 | -8.3 % | 0.909 .. 1.077 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 983 | 917.5 | -6.7 % | 0.833 .. 1.000 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 195054 | 191169 | -2.0 % | 0.976 .. 1.024 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 16610 | 17649 | +6.3 % | 1.034 .. 1.063 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024 | rtt_p99_us | 8389 | 7864 | -6.3 % | 0.875 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9437 | +0.0 % | 0.889 .. 1.000 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 189326 | 189164 | -0.1 % | 0.987 .. 1.010 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 16929 | 17852 | +5.5 % | 1.039 .. 1.062 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 27263 | 25166 | -7.7 % | 0.923 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 29360 | 28136 | -4.2 % | 0.857 .. 1.004 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 117782 | 118146 | +0.3 % | 0.970 .. 1.008 | 14.3 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 23886 | 23045 | -3.5 % | 0.955 .. 1.013 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 1311 | 1311 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 1966 | 2228 | +13.3 % | 0.933 .. 1.600 | 12.5 % (measured spread) | worse, beyond 12.5 % |
| oneway-4k | messages_per_s | 345362 | 365266 | +5.8 % | 1.055 .. 1.091 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 10861 | 10280 | -5.4 % | 0.929 .. 0.950 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 347781 | 329200 | -5.3 % | 0.905 .. 0.995 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10622 | 10191 | -4.1 % | 0.931 .. 0.972 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 47939 | 48408 | +1.0 % | 0.905 .. 1.171 | 54.3 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 33872 | 32991 | -2.6 % | 0.946 .. 1.007 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 33554 | 35652 | +6.3 % | 1.000 .. 1.000 | 1684.8 % (measured spread) | within |
| mixed | rtt_p999_us | 37749 | 37749 | +0.0 % | 0.900 .. 1.016 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 52328 | 52492 | +0.3 % | 0.980 .. 1.034 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 61428 | 62405 | +1.6 % | 0.906 .. 1.094 | 8.8 % (measured spread) | within |
| rr-16k | rtt_p99_us | 1966 | 1901 | -3.3 % | 0.933 .. 1.071 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 2621 | 2621 | +0.0 % | 0.909 .. 1.100 | 42.2 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.788 | 1.796 | +0.4 % | 0.991 .. 1.004 | 8 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1585393 | 1546694 | -2.4 % | 0.972 .. 0.986 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 1024041 | 1074075 | +4.9 % | 0.831 .. 1.099 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 3177 | 2446 | -23.0 % | 0.770 .. 0.842 | 11.7 % (measured spread) | better, beyond 11.7 % |

## Runs left out

| point | side | round | why |
| --- | --- | --- | --- |
| rr-64 | b | 4 | excluded: noisy_neighbour: other work used 26% of the run's CPUs before the start (limit 20%) |
| rr-64 | a | 6 | excluded: noisy_neighbour: other work used 26% of the run's CPUs before the start (limit 20%) |
| rr-1024 | a | 2 | excluded: noisy_neighbour: other work used 26% of the run's CPUs before the start (limit 20%) |
| rr-1024 | b | 6 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| loss-1 | a | 3 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-4k | a | 3 | excluded: noisy_neighbour: other work used 22% of the run's CPUs before the start (limit 20%) |
| oneway-4k | b | 5 | excluded: noisy_neighbour: other work used 24% of the run's CPUs before the start (limit 20%) |
| oneway-4k | a | 6 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-4k | b | 6 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| mixed | a | 3 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| bulk-1m | a | 5 | excluded: noisy_neighbour: other work used 25% of the run's CPUs before the start (limit 20%) |
| oneway-4k-consume | a | 5 | excluded: noisy_neighbour: other work used 24% of the run's CPUs before the start (limit 20%) |
