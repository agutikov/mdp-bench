# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 207, 220.4, 208.5, 208.3, 221.1, 210.2 | AC on, profile performance, governor performance x8, load 0.41/0.48/1.25 | AC on, profile performance, governor performance x8, load 4.06/4.04/3.5 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/window-after/mdp-bench/build/bench-release --no-build --only rr-1,rr-64,rr-1024,rr-4096,loss-1,oneway-4k,peers-16,mixed,rr-16k,bulk-1m,oneway-4k-consume,rr-1024-consume --rounds 6 --target oneway-4k-consume:cpu_ns_per_unit --out runs/quick-opt-window-1

## Keep rule

targets: oneway-4k-consume; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **not kept**

* oneway-4k-consume cpu_ns_per_unit: -5.6 %, within

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28390 | 28467 | +0.3 % | 0.968 .. 1.021 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60755 | 60844 | +0.1 % | 0.988 .. 1.030 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 40.96 | 43.01 | +5.0 % | 0.818 .. 1.222 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 262.1 | +0.0 % | 1.000 .. 1.000 | 42.9 % (measured spread) | within |
| rr-64 | messages_per_s | 122015 | 127047 | +4.1 % | 1.039 .. 1.049 | 6 % (measured spread) | within |
| rr-64 | cpu_ns_per_unit | 16780 | 16003 | -4.6 % | 0.946 .. 0.957 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 786.4 | 786.4 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-64 | rtt_p999_us | 917.5 | 917.5 | +0.0 % | 0.875 .. 1.571 | 18.5 % (measured spread) | within |
| rr-1024 | messages_per_s | 182564 | 193452 | +6.0 % | 1.049 .. 1.067 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 16092 | 15275 | -5.1 % | 0.938 .. 0.953 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 8389 | 7864 | -6.3 % | 0.937 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9856 | 9437 | -4.2 % | 0.900 .. 1.000 | 35.4 % (measured spread) | within |
| rr-4096 | messages_per_s | 177406 | 190928 | +7.6 % | 1.053 .. 1.090 | 6 % (measured spread) | better, beyond 6 % |
| rr-4096 | cpu_ns_per_unit | 16445 | 15499 | -5.7 % | 0.937 .. 0.951 | 6 % (measured spread) | within |
| rr-4096 | rtt_p99_us | 27263 | 25166 | -7.7 % | 0.857 .. 1.000 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 29360 | 27263 | -7.1 % | 0.650 .. 1.071 | 970.8 % (measured spread) | within |
| loss-1 | messages_per_s | 15367 | 15150 | -1.4 % | 0.964 .. 1.022 | 6 % (measured spread) | within |
| loss-1 | cpu_ns_per_unit | 38939 | 36878 | -5.3 % | 0.937 .. 0.987 | 23.1 % (measured spread) | within |
| loss-1 | rtt_p99_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| loss-1 | rtt_p999_us | 201327 | 201327 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| oneway-4k | messages_per_s | 325705 | 329763 | +1.2 % | 1.003 .. 1.074 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8388 | 8220 | -2.0 % | 0.969 .. 0.984 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 345215 | 375569 | +8.8 % | 1.026 .. 1.191 | 62.1 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 12114 | 10939 | -9.7 % | 0.872 .. 0.931 | 17.6 % (measured spread) | within |
| mixed | messages_per_s | 72761 | 64744 | -11.0 % | 0.839 .. 1.135 | 43.5 % (measured spread) | within |
| mixed | cpu_ns_per_unit | 23608 | 24243 | +2.7 % | 0.929 .. 1.100 | 40.9 % (measured spread) | within |
| mixed | rtt_p99_us | 3801 | 4063 | +6.9 % | 0.833 .. 1.286 | 12.5 % (measured spread) | within |
| mixed | rtt_p999_us | 37749 | 37749 | +0.0 % | 1.000 .. 1.000 | 40 % (measured spread) | within |
| rr-16k | messages_per_s | 48651 | 48871 | +0.5 % | 0.984 .. 1.018 | 6 % (measured spread) | within |
| rr-16k | cpu_ns_per_unit | 58136 | 57659 | -0.8 % | 0.976 .. 1.025 | 6 % (measured spread) | within |
| rr-16k | rtt_p99_us | 2097 | 2097 | +0.0 % | 0.937 .. 1.125 | 15.4 % (measured spread) | within |
| rr-16k | rtt_p999_us | 3146 | 2884 | -8.3 % | 0.786 .. 1.000 | 27.6 % (measured spread) | within |
| bulk-1m | payload_gbytes_per_s | 1.825 | 1.831 | +0.3 % | 0.992 .. 1.013 | 5 % (measured spread) | within |
| bulk-1m | cpu_ns_per_unit | 1714191 | 1709171 | -0.3 % | 0.990 .. 1.003 | 5 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 371699 | 359149 | -3.4 % | 0.928 .. 1.183 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4826 | 4556 | -5.6 % | 0.834 .. 0.955 | 6 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 315835 | 357079 | +13.1 % | 1.059 .. 1.155 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 9356 | 7874 | -15.8 % | 0.835 .. 0.893 | 6 % (measured spread) | better, beyond 6 % |
