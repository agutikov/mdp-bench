# Quick set: A/B

A: mdp=d6072f6664c8 bench=65c35f1a7e24
B: mdp=aea5661c966d bench=65c35f1a7e24

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 59.8, 59.8, 59.6, 59.6, 59.6, 59.7 | AC on, profile performance, governor performance x4, load 2.86/3.73/3.41 | AC on, profile performance, governor performance x4, load 4.27/4.1/3.7 |

    run_benchmarks.sh quick build/sides/window-before/mdp-bench/build/bench-release build/sides/window-after/mdp-bench/build/bench-release --no-build --only oneway-4k-consume,rr-1024-consume,rr-1024,oneway-4k --rounds 6 --target oneway-4k-consume:cpu_ns_per_unit --out runs/quick-opt-window-1-again

## Keep rule

targets: oneway-4k-consume; each must be `better` beyond its threshold and no metric of any point `worse` beyond its own: **kept**

* oneway-4k-consume cpu_ns_per_unit: -7.1 %, better, beyond 6 %

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 185253 | 195651 | +5.6 % | 1.050 .. 1.075 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15935 | 15158 | -4.9 % | 0.946 .. 0.954 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 0.875 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 8913 | -5.6 % | 0.889 .. 1.000 | 35.4 % (measured spread) | within |
| oneway-4k | messages_per_s | 326510 | 332337 | +1.8 % | 0.993 .. 1.030 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 8357 | 8095 | -3.1 % | 0.961 .. 0.975 | 6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 378971 | 367422 | -3.0 % | 0.918 .. 1.011 | 6 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4816 | 4472 | -7.1 % | 0.915 .. 0.949 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | messages_per_s | 320401 | 361730 | +12.9 % | 1.088 .. 1.151 | 6 % (measured spread) | better, beyond 6 % |
| rr-1024-consume | cpu_ns_per_unit | 9230 | 7773 | -15.8 % | 0.830 .. 0.851 | 6 % (measured spread) | better, beyond 6 % |
