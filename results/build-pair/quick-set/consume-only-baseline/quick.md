# Quick set: A/B

A: mdp=3c08667c8b4c bench=c9866f0106a2
B: mdp=d6072f6664c8 bench=4365fb9b58bb

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 221.5, 214, 208.3, 210.8, 221, 220.3 | AC on, profile performance, governor performance x8, load 4.39/3.81/3.46 | AC on, profile performance, governor performance x8, load 2.72/3.15/3.5 |

    run_benchmarks.sh quick <repo>/build/sides/consume-unoptimized/mdp-bench/build/bench-release <repo>/build/sides/consume-main/mdp-bench/build/bench-release --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --rounds 6 --no-build --out runs/quick-consume-baseline-1

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 731.5 | 28504 | +3796.9 % | 38.005 .. 39.603 | 17.3 % (measured spread) | better, beyond 17.3 % |
| rr-1 | cpu_ns_per_unit | 220858 | 60718 | -72.5 % | 0.267 .. 0.281 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1 | rtt_p99_us | 2359 | 40.96 | -98.3 % | 0.016 .. 0.019 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-1 | rtt_p999_us | 2621 | 262.1 | -90.0 % | 0.091 .. 0.100 | 42.9 % (measured spread) | better, beyond 42.9 % |
| rr-64 | messages_per_s | 29444 | 122978 | +317.7 % | 3.935 .. 4.360 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 28391 | 16820 | -40.8 % | 0.581 .. 0.617 | 7.4 % (measured spread) | better, beyond 7.4 % |
| rr-64 | rtt_p99_us | 3146 | 786.4 | -75.0 % | 0.250 .. 0.271 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-64 | rtt_p999_us | 3408 | 917.5 | -73.1 % | 0.250 .. 0.464 | 18.5 % (measured spread) | better, beyond 18.5 % |
| rr-1024 | messages_per_s | 146146 | 183128 | +25.3 % | 1.245 .. 1.262 | 6.5 % (measured spread) | better, beyond 6.5 % |
| rr-1024 | cpu_ns_per_unit | 19381 | 16107 | -16.9 % | 0.824 .. 0.846 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024 | rtt_p99_us | 9437 | 8389 | -11.1 % | 0.800 .. 0.889 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 11534 | 9437 | -18.2 % | 0.750 .. 0.900 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 145148 | 180242 | +24.2 % | 1.227 .. 1.249 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 19596 | 16326 | -16.7 % | 0.827 .. 0.837 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | rtt_p99_us | 33554 | 27263 | -18.8 % | 0.778 .. 0.867 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 37749 | 28312 | -25.0 % | 0.722 .. 0.900 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 10773 | 15365 | +42.6 % | 1.378 .. 1.459 | 6 % (measured spread) | better, beyond 6 % |
| loss-1 | cpu_ns_per_unit | 46981 | 38391 | -18.3 % | 0.777 .. 0.900 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 218104 | 201327 | -7.7 % | 0.923 .. 0.923 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 218104 | 201327 | -7.7 % | 0.923 .. 0.923 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 279411 | 328329 | +17.5 % | 1.161 .. 1.201 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k | cpu_ns_per_unit | 9470 | 8337 | -12.0 % | 0.870 .. 0.886 | 6 % (measured spread) | better, beyond 6 % |
| peers-16 | messages_per_s | 302292 | 326966 | +8.2 % | 0.991 .. 1.300 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 13957 | 12277 | -12.0 % | 0.855 .. 0.898 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 19139 | 73861 | +285.9 % | 3.696 .. 4.244 | 43.5 % (measured spread) | better, beyond 43.5 % |
| mixed | cpu_ns_per_unit | 55873 | 22338 | -60.0 % | 0.377 .. 0.436 | 40.9 % (measured spread) | better, beyond 40.9 % |
| mixed | rtt_p99_us | 37749 | 3408 | -91.0 % | 0.083 .. 0.111 | 12.5 % (measured spread) | better, beyond 12.5 % |
| mixed | rtt_p999_us | 39846 | 37749 | -5.3 % | 0.900 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 28455 | 49258 | +73.1 % | 1.668 .. 1.770 | 6 % (measured spread) | better, beyond 6 % |
| rr-16k | cpu_ns_per_unit | 64471 | 57978 | -10.1 % | 0.874 .. 0.927 | 6 % (measured spread) | better, beyond 6 % |
| rr-16k | rtt_p99_us | 3408 | 2032 | -40.4 % | 0.577 .. 0.692 | 15.4 % (measured spread) | better, beyond 15.4 % |
| rr-16k | rtt_p999_us | 3670 | 2753 | -25.0 % | 0.643 .. 0.800 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.794 | 1.815 | +1.2 % | 1.001 .. 1.029 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1700299 | 1722281 | +1.3 % | 1.000 .. 1.022 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 326562 | 371634 | +13.8 % | 1.099 .. 1.166 | 6 % (measured spread) | better, beyond 6 % |
| oneway-4k-consume | cpu_ns_per_unit | 5867 | 4859 | -17.2 % | 0.821 .. 0.839 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | messages_per_s | 212991 | 318987 | +49.8 % | 1.486 .. 1.515 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 12249 | 9295 | -24.1 % | 0.753 .. 0.763 | 6 % (measured spread) | better, beyond 6 % |
