# Quick set: A/B

A: mdp=611fb1cf15b6 bench=9fe28770a939
B: mdp=611fb1cf15b6 bench=9fe28770a939 config=receive_gather_pause=200us

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 6 | 43, 43, 43, 43, 43, 43 | AC on, profile performance, governor performance x4, load 3.47/3.65/3.85 | AC on, profile performance, governor performance x4, load 3.03/3.28/3.64 |

    run_benchmarks.sh quick build/sides/new/mdp-bench/build/bench-release build/sides/rx-gather-200us/bench-release --rounds 6 --out runs/options/rx-gather-200us-confirm-1k --no-build --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml --only oneway-1k,oneway-1k-consume,rr-1k

## Worse beyond the threshold

* oneway-1k-consume messages_per_s: -24.2 % (threshold 11.2 %)

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| oneway-1k | messages_per_s | 770657 | 823454 | +6.9 % | 1.052 .. 1.078 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k | cpu_ns_per_unit | 3281 | 3030 | -7.7 % | 0.915 .. 0.930 | 6 % (measured spread) | better, beyond 6 % |
| oneway-1k-consume | messages_per_s | 1076695 | 815852 | -24.2 % | 0.752 .. 0.779 | 11.2 % (measured spread) | worse, beyond 11.2 % |
| oneway-1k-consume | cpu_ns_per_unit | 2573 | 2525 | -1.9 % | 0.956 .. 0.992 | 6 % (measured spread) | within |
| rr-1k | messages_per_s | 498699 | 472597 | -5.2 % | 0.943 .. 0.952 | 6 % (measured spread) | within |
| rr-1k | cpu_ns_per_unit | 6442 | 6433 | -0.1 % | 0.992 .. 1.004 | 6 % (measured spread) | within |
| rr-1k | rtt_p99_us | 2621 | 2621 | +0.0 % | 1.000 .. 1.100 | 38.2 % (measured spread) | within |
| rr-1k | rtt_p999_us | 3146 | 3146 | +0.0 % | 0.917 .. 1.083 | 50 % (measured spread) | within |
