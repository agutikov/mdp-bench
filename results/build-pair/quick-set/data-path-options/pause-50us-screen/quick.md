# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_wait_pause=50us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 143.1, 143, 155.8 | AC on, profile performance, governor performance x8, load 4.44/3.86/3.78 | AC on, profile performance, governor performance x8, load 3.72/3.6/3.64 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/pause-50us/bench-release --rounds 3 --out runs/options/pause-50us-screen --no-build --only rr-1,rr-64,rr-1024,rr-4096,oneway-4k,peers-16,oneway-4k-consume,rr-1024-consume

## Worse beyond the threshold

* rr-1024 cpu_ns_per_unit: +6.3 % (threshold 6 %)
* rr-4096 cpu_ns_per_unit: +6.6 % (threshold 6 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 28984 | 29385 | +1.4 % | 1.013 .. 1.015 | 17.3 % (measured spread) | within |
| rr-1 | cpu_ns_per_unit | 60688 | 60335 | -0.6 % | 0.993 .. 0.995 | 10.9 % (measured spread) | within |
| rr-1 | rtt_p99_us | 36.86 | 36.86 | +0.0 % | 1.000 .. 1.000 | 12.5 % (measured spread) | within |
| rr-1 | rtt_p999_us | 262.1 | 106.5 | -59.4 % | 0.406 .. 0.406 | 42.9 % (measured spread) | better, beyond 42.9 % |
| rr-64 | messages_per_s | 121467 | 189745 | +56.2 % | 1.551 .. 1.580 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 14667 | 14747 | +0.5 % | 0.996 .. 1.010 | 7.4 % (measured spread) | within |
| rr-64 | rtt_p99_us | 720.9 | 491.5 | -31.8 % | 0.682 .. 0.682 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-64 | rtt_p999_us | 786.4 | 589.8 | -25.0 % | 0.750 .. 0.750 | 29.7 % (measured spread) | within |
| rr-1024 | messages_per_s | 202278 | 193944 | -4.1 % | 0.956 .. 0.959 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 13683 | 14551 | +6.3 % | 1.062 .. 1.065 | 6 % (measured spread) | worse, beyond 6 % |
| rr-1024 | rtt_p99_us | 7340 | 7864 | +7.1 % | 1.071 .. 1.071 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 7864 | 8389 | +6.7 % | 1.000 .. 1.200 | 47.2 % (measured spread) | within |
| rr-4096 | messages_per_s | 199877 | 190982 | -4.5 % | 0.954 .. 0.962 | 6 % (measured spread) | within |
| rr-4096 | cpu_ns_per_unit | 13848 | 14762 | +6.6 % | 1.065 .. 1.066 | 6 % (measured spread) | worse, beyond 6 % |
| rr-4096 | rtt_p99_us | 23069 | 25166 | +9.1 % | 1.091 .. 1.091 | 25.8 % (measured spread) | within |
| rr-4096 | rtt_p999_us | 24575 | 25166 | +2.4 % | 1.000 .. 1.089 | 970.8 % (measured spread) | within |
| oneway-4k | messages_per_s | 349233 | 353130 | +1.1 % | 1.006 .. 1.014 | 6 % (measured spread) | within |
| oneway-4k | cpu_ns_per_unit | 6789 | 7168 | +5.6 % | 1.055 .. 1.056 | 6 % (measured spread) | within |
| peers-16 | messages_per_s | 353939 | 373629 | +5.6 % | 1.025 .. 1.120 | 68.4 % (measured spread) | within |
| peers-16 | cpu_ns_per_unit | 10281 | 10581 | +2.9 % | 1.029 .. 1.084 | 17.6 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 936280 | 961497 | +2.7 % | 1.001 .. 1.036 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 2873 | 2865 | -0.3 % | 0.997 .. 1.009 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 494633 | 477925 | -3.4 % | 0.951 .. 0.971 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 6442 | 6806 | +5.7 % | 1.051 .. 1.065 | 8.5 % (measured spread) | within |
