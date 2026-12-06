# Quick set: one build

A: mdp=d6072f6664c8 bench=4365fb9b58bb

**Orientation only** (short windows, one repeat per round, the host state below): not results; the full suite re-takes what is to be quoted.

## Takes

| take | rounds | seconds per round | before | after |
| --- | --- | --- | --- | --- |
| 1 | 1 | 97.4 | AC on, profile performance, governor performance x8, load 1.1/2.61/3.29 | AC on, profile performance, governor performance x8, load 3.09/2.83/3.3 |

    run_benchmarks.sh quick <repo>/build/sides/consume-main/mdp-bench/build/bench-release --no-build --out runs/quick-consume-pass-2

## The points

| point | what | window | metric | median | least .. largest | spread | rounds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| rr-1 | request/response, 4 KiB, 1 request open | 8 s (1 s warm-up) | messages_per_s | 29055 | 29055 .. 29055 | one round | 1 |
| rr-1 | request/response, 4 KiB, 1 request open | 8 s (1 s warm-up) | cpu_ns_per_unit | 60067 | 60067 .. 60067 | one round | 1 |
| rr-1 | request/response, 4 KiB, 1 request open | 8 s (1 s warm-up) | rtt_p99_us | 36.86 | 36.86 .. 36.86 | one round | 1 |
| rr-1 | request/response, 4 KiB, 1 request open | 8 s (1 s warm-up) | rtt_p999_us | 262.1 | 262.1 .. 262.1 | one round | 1 |
| rr-64 | request/response, 4 KiB, 64 open | 7 s (1 s warm-up) | messages_per_s | 122848 | 122848 .. 122848 | one round | 1 |
| rr-64 | request/response, 4 KiB, 64 open | 7 s (1 s warm-up) | cpu_ns_per_unit | 16730 | 16730 .. 16730 | one round | 1 |
| rr-64 | request/response, 4 KiB, 64 open | 7 s (1 s warm-up) | rtt_p99_us | 786.4 | 786.4 .. 786.4 | one round | 1 |
| rr-64 | request/response, 4 KiB, 64 open | 7 s (1 s warm-up) | rtt_p999_us | 917.5 | 917.5 .. 917.5 | one round | 1 |
| rr-1024 | request/response, 4 KiB, 1024 open | 7 s (1 s warm-up) | messages_per_s | 184763 | 184763 .. 184763 | one round | 1 |
| rr-1024 | request/response, 4 KiB, 1024 open | 7 s (1 s warm-up) | cpu_ns_per_unit | 15945 | 15945 .. 15945 | one round | 1 |
| rr-1024 | request/response, 4 KiB, 1024 open | 7 s (1 s warm-up) | rtt_p99_us | 8389 | 8389 .. 8389 | one round | 1 |
| rr-1024 | request/response, 4 KiB, 1024 open | 7 s (1 s warm-up) | rtt_p999_us | 9437 | 9437 .. 9437 | one round | 1 |
| rr-4096 | request/response, 4 KiB, 4096 open | 7 s (1 s warm-up) | messages_per_s | 180468 | 180468 .. 180468 | one round | 1 |
| rr-4096 | request/response, 4 KiB, 4096 open | 7 s (1 s warm-up) | cpu_ns_per_unit | 16227 | 16227 .. 16227 | one round | 1 |
| rr-4096 | request/response, 4 KiB, 4096 open | 7 s (1 s warm-up) | rtt_p99_us | 27263 | 27263 .. 27263 | one round | 1 |
| rr-4096 | request/response, 4 KiB, 4096 open | 7 s (1 s warm-up) | rtt_p999_us | 29360 | 29360 .. 29360 | one round | 1 |
| loss-1 | request/response, 4 KiB, 64 open, 1 % loss | 7 s (1 s warm-up) | messages_per_s | 15468 | 15468 .. 15468 | one round | 1 |
| loss-1 | request/response, 4 KiB, 64 open, 1 % loss | 7 s (1 s warm-up) | cpu_ns_per_unit | 36868 | 36868 .. 36868 | one round | 1 |
| loss-1 | request/response, 4 KiB, 64 open, 1 % loss | 7 s (1 s warm-up) | rtt_p99_us | 201327 | 201327 .. 201327 | one round | 1 |
| loss-1 | request/response, 4 KiB, 64 open, 1 % loss | 7 s (1 s warm-up) | rtt_p999_us | 201327 | 201327 .. 201327 | one round | 1 |
| oneway-4k | one-way 4 KiB, one sender | 7 s (1 s warm-up) | messages_per_s | 329092 | 329092 .. 329092 | one round | 1 |
| oneway-4k | one-way 4 KiB, one sender | 7 s (1 s warm-up) | cpu_ns_per_unit | 8274 | 8274 .. 8274 | one round | 1 |
| peers-16 | one-way 4 KiB, 16 senders to one receiver | 7 s (1 s warm-up) | messages_per_s | 310429 | 310429 .. 310429 | one round | 1 |
| peers-16 | one-way 4 KiB, 16 senders to one receiver | 7 s (1 s warm-up) | cpu_ns_per_unit | 12151 | 12151 .. 12151 | one round | 1 |
| mixed | request/response, 4 KiB, 64 open, beside one 64 MiB transfer | 7 s (1 s warm-up) | messages_per_s | 77799 | 77799 .. 77799 | one round | 1 |
| mixed | request/response, 4 KiB, 64 open, beside one 64 MiB transfer | 7 s (1 s warm-up) | cpu_ns_per_unit | 21865 | 21865 .. 21865 | one round | 1 |
| mixed | request/response, 4 KiB, 64 open, beside one 64 MiB transfer | 7 s (1 s warm-up) | rtt_p99_us | 3408 | 3408 .. 3408 | one round | 1 |
| mixed | request/response, 4 KiB, 64 open, beside one 64 MiB transfer | 7 s (1 s warm-up) | rtt_p999_us | 37749 | 37749 .. 37749 | one round | 1 |
| rr-16k | request/response, 16 KiB (four blocks each way), 64 open | 7 s (1 s warm-up) | messages_per_s | 50589 | 50589 .. 50589 | one round | 1 |
| rr-16k | request/response, 16 KiB (four blocks each way), 64 open | 7 s (1 s warm-up) | cpu_ns_per_unit | 56631 | 56631 .. 56631 | one round | 1 |
| rr-16k | request/response, 16 KiB (four blocks each way), 64 open | 7 s (1 s warm-up) | rtt_p99_us | 1966 | 1966 .. 1966 | one round | 1 |
| rr-16k | request/response, 16 KiB (four blocks each way), 64 open | 7 s (1 s warm-up) | rtt_p999_us | 2359 | 2359 .. 2359 | one round | 1 |
| bulk-1m | one-way 1 MiB, 64 open | 6 s (1 s warm-up) | payload_gbytes_per_s | 1.827 | 1.827 .. 1.827 | one round | 1 |
| bulk-1m | one-way 1 MiB, 64 open | 6 s (1 s warm-up) | cpu_ns_per_unit | 1704197 | 1704197 .. 1704197 | one round | 1 |
| oneway-4k-consume | one-way 4 KiB, one sender, the peers neither write nor read the payload | 5 s (1 s warm-up) | messages_per_s | 386773 | 386773 .. 386773 | one round | 1 |
| oneway-4k-consume | one-way 4 KiB, one sender, the peers neither write nor read the payload | 5 s (1 s warm-up) | cpu_ns_per_unit | 4792 | 4792 .. 4792 | one round | 1 |
