# Quick set: A/B

A: mdp=62168773d824 bench=ff3c1fde5e30
B: mdp=96fa5f022583 bench=ff3c1fde5e30

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 3 | 48.1, 48.1, 48.1 | AC on, profile performance, governor performance x4, load 3.55/3.65/3.65 | AC on, profile performance, governor performance x4, load 4.54/4.1/3.82 |

    run_benchmarks.sh quick build/sides/engine-pausing/mdp-bench/build/bench-release build/sides/engine-after/mdp-bench/build/bench-release --no-build --rounds 3 --only rr-1,rr-64,oneway-4k-consume --out runs/quick-engine-spin-pause

## Every point and metric

| point | metric | A median | B median | delta | pair ratios | threshold | judgement |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | messages_per_s | 8544 | 38170 | +346.7 % | 4.375 .. 4.529 | 17.3 % (measured spread) | better, beyond 17.3 % |
| rr-1 | cpu_ns_per_unit | 374248 | 102385 | -72.6 % | 0.269 .. 0.282 | 10.9 % (measured spread) | better, beyond 10.9 % |
| rr-1 | rtt_p99_us | 131.1 | 26.62 | -79.7 % | 0.203 .. 0.203 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-1 | rtt_p999_us | 180.2 | 40.96 | -77.3 % | 0.205 .. 0.250 | 42.9 % (measured spread) | better, beyond 42.9 % |
| rr-64 | messages_per_s | 113928 | 156952 | +37.8 % | 1.375 .. 1.397 | 6 % (measured spread) | better, beyond 6 % |
| rr-64 | cpu_ns_per_unit | 24626 | 19524 | -20.7 % | 0.783 .. 0.794 | 7.4 % (measured spread) | better, beyond 7.4 % |
| rr-64 | rtt_p99_us | 852 | 655.4 | -23.1 % | 0.769 .. 0.846 | 12.5 % (measured spread) | better, beyond 12.5 % |
| rr-64 | rtt_p999_us | 1049 | 786.4 | -25.0 % | 0.750 .. 0.812 | 29.7 % (measured spread) | within |
| oneway-4k-consume | messages_per_s | 953741 | 1299114 | +36.2 % | 1.354 .. 1.389 | 45.4 % (measured spread) | within |
| oneway-4k-consume | cpu_ns_per_unit | 3373 | 2686 | -20.4 % | 0.795 .. 0.807 | 11.7 % (measured spread) | better, beyond 11.7 % |
