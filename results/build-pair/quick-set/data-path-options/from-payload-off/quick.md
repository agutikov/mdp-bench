# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_segmentation=false;receive_coalescing=false
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=send_from_payload=true;send_segmentation=false;receive_coalescing=false

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 43.2, 43.3, 43 | AC on, profile performance, governor performance x4, load 3.26/3.66/3.56 | AC on, profile performance, governor performance x4, load 3.59/3.67/3.57 |

    run_benchmarks.sh quick build/sides/off-defaults/bench-release build/sides/off-from-payload/bench-release --rounds 3 --out runs/options/from-payload-off --no-build --only rr-1024,oneway-4k-consume,rr-1024-consume

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1024 | messages_per_s | 195425 | 196344 | +0.5 % | 1.000 .. 1.008 | 6.5 % (measured spread) | within |
| rr-1024 | cpu_ns_per_unit | 15246 | 15174 | -0.5 % | 0.993 .. 0.996 | 6 % (measured spread) | within |
| rr-1024 | rtt_p99_us | 7864 | 7864 | +0.0 % | 1.000 .. 1.000 | 42.2 % (measured spread) | within |
| rr-1024 | rtt_p999_us | 9437 | 9331 | -1.1 % | 0.987 .. 1.125 | 47.2 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 480297 | 518838 | +8.0 % | 0.988 .. 1.175 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 4182 | 4247 | +1.6 % | 1.008 .. 1.017 | 11.7 % (measured spread) | within |
| rr-1024-consume | messages_per_s | 376804 | 380374 | +0.9 % | 1.009 .. 1.012 | 10.9 % (measured spread) | within |
| rr-1024-consume | cpu_ns_per_unit | 7922 | 7880 | -0.5 % | 0.993 .. 0.995 | 8.5 % (measured spread) | within |
