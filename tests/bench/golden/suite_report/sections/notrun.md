# Not run, not tested, and the commands

Label of every number: **orientation only, profile=balanced, governor=powersave**.

## Items that did not run, with the command that takes them

Every selected item ran.

## What is not in the suite

| id | why | by hand |
| --- | --- | --- |
| netem-readback | the netem read-back of the harness needs root and the namespaces | `sudo python3 tools/bench/validate/netem_readback.py` |
| probe-sleep-20us | the probe of B-1 builds a scratch copy of the tree with one constant changed and measures that build: the suite changes no source and builds only the tree under test | `the recipe of the entry B-1 of the bottleneck list; then python3 tools/profile/profile.py run reqresp_open64 --peer <scratch mdp_peer> --out runs/profiles/reqresp_open64.sleep20us.r1` |
| profile-kernel-side | kernel-side samples, lock contention and a system call count without strace's slowdown need root | `sudo sysctl -w kernel.perf_event_paranoid=1 && python3 tools/profile/profile.py run bulk_1mib_1k --force; sudo perf lock record -p PID -- sleep 5; sudo bpftrace -e 'tracepoint:syscalls:sys_enter_* /pid == PID/ { @[probe] = count(); }'` |
| drive-io | drive I/O is never run by the suite: the owner is asked first (no sweep or job reads or writes a drive) | `none` |
| compare-original | the pinned comparison of the preserved original against the current tree is a tool of its own; in the suite the original is the `original` variant of cores_iops, off unless `--with-original`: no figure of the report is made of it | `python3 tools/compare_original/run.py --repeats 3` |
| send-side-readings | the readings of what bounds the one-way points, of the kernel's datagram path alone and of long messages against a receiver's memory preload a tap, run a raw program or change a process of the run: tools of their own, none a sweep of the suite | `python3 tools/profile/send_side.py take BUILD runs/diagnosis; python3 tools/profile/send_side.py report runs/diagnosis --json results/send-side/diagnosis.json > results/send-side/diagnosis.md (results/send-side/diagnosis-after.json and results/send-side/diagnosis-after.md: the same of a later build); python3 tools/profile/raw_reference.py BUILD results/send-side/raw-reference.json; python3 tools/profile/large_transfer.py BUILD results/send-side/large-transfer.json; python3 tools/profile/large_transfer.py BUILD results/send-side/large-transfer-coalescing.json --settings default,apart,all,all-apart` |
| oneway-1k-profiles | the profiles of the one-way 1 KiB points and the readings beside them take builds of their own (tcmalloc, a tap on the system calls, a build with debug information, a probe build): taken by hand, no sweep or item of the suite | `python3 tools/profile/profile.py run NAME --configs tools/profile/configs_1k.toml --publish results/profiles/NAME, NAME of results/profiles/oneway_1k_consume, results/profiles/oneway_1k, results/profiles/oneway_1k_consume_keys, results/profiles/oneway_1k_consume_window4096, results/profiles/oneway_1k_consume_keys_window4096 (the jobs with keys: --peer of a side made by python3 tools/builds.py make NAME --mdp REV --bench REV --bench-option allocator=tcmalloc); beside them python3 tools/profile/send_side.py take and report, tools/profile/cost_split.py, tools/profile/probe_rates.py and tools/profile/probe_pairs.py, whose readings are the .json files of those folders; results/profiles/oneway_1k_consume_window4096_defaults and its tap.json: python3 tools/bench/ladder.py take --rungs f; the same jobs on the assembled build, with --publish: results/profiles/oneway_1k.assembled and results/profiles/oneway_1k_batch_consume_window4096.assembled` |
| not-tested | no sweep, tool or driver: framed TCP batching, cork and nodelay; udp_mmsg at 16 and 64 MiB; a TCP socket buffer above 128 KiB; one-way sizes between 1 KiB and 1 MiB; the message completion time as a distribution; a step-down of the offered load; fairness between unequal sources; N independent pairs on their own cores; eviction under load and a returning evicted peer; a reorder window beyond the timer; Gilbert-Elliott burst loss | `not tested` |

## How every number is re-taken

Every number of the section pages is read from `tables/<sweep>.csv` (the page of the sweep says how: the sweep's command, then the report command) or from a reader whose command is printed above its output; the readers are these `[[derive]]` entries of `tools/bench/suite.toml`:

| derive | command |
| --- | --- |
| `report-tables` | `python3 tools/bench/report.py <DATA>/runs --out <DATA>/report/tables --orientation --noise <DATA>/report/noise.json` |
| `noise-bound` | `python3 tools/bench/noise.py <DATA>/runs <DATA>/noise/take-b --sweeps msgsize_iops,msgsize_bulk,cores_iops,reqresp_cores --confirm <DATA>/noise/take-c --out <DATA>/report/noise.json --state 'orientation only, profile=balanced, governor=powersave' --source 'python3 tools/bench/suite.py report <DATA>'` |
| `ceilings-iops` | `python3 tools/bench/ceilings.py <DATA>/runs msgsize_iops --variants tcp_framed,udp_mmsg,udp_raw,iperf_tcp,iperf_udp` |
| `ceilings-bulk` | `python3 tools/bench/ceilings.py <DATA>/runs msgsize_bulk --variants tcp_framed,udp_mmsg,iperf_tcp` |
| `ceilings-tcp-buffer` | not produced here |
| `ceilings-cores` | `python3 tools/bench/ceilings.py <DATA>/runs cores_iops --variants tcp_framed,udp_mmsg,iperf_tcp` |
| `ceilings-reqresp-cores` | `python3 tools/bench/ceilings.py <DATA>/runs reqresp_cores --variants tcp_framed,udp_mmsg` |
| `calibration` | not produced here |
| `extras-primary` | `python3 tools/bench/extras.py <DATA>/runs reqresp_outstanding_mtu9000 --variants unoptimized` |
| `extras-bulk` | not produced here |
| `extras-iops` | `python3 tools/bench/extras.py <DATA>/runs msgsize_iops --variants unoptimized` |
| `extras-loss` | not produced here |
| `extras-load` | not produced here |
| `extras-duplication` | not produced here |
| `stalls-loss` | not produced here |
| `stalls-load` | not produced here |
| `stalls-load-oneway` | not produced here |
| `unfinished-loss` | not produced here |
| `overload` | not produced here |
| `overload-fairness` | not produced here |
| `scaling` | `python3 tools/bench/scaling.py <DATA>/runs reqresp_cores cores_iops` |
| `scaling-state` | `python3 tools/bench/scaling.py <DATA>/runs reqresp_cores cores_iops --state` |
| `recovery` | not produced here |
| `profile-rates` | not produced here |
| `profile-pictures` | not produced here |
| `bottleneck-ranking` | `python3 tools/bench/lib/suite_report.py ranking <DATA>/profiles` |
| `drift-guard` | `python3 tools/bench/lib/suite_report.py drift <DATA>/drift/start <DATA>/drift/end` |
| `anomaly-flags` | `python3 tools/bench/lib/suite_report.py flags <DATA>/runs` |
| `hypotheses` | `python3 tools/bench/lib/suite_report.py hypotheses <DATA>/runs` |
| `crossovers` | `python3 tools/bench/lib/suite_report.py crossovers <DATA>/runs --sweeps msgsize_iops,reqresp_outstanding_mtu9000,msgsize_bulk` |

The sweeps and the other items: `python3 tools/bench/suite.py plan` prints each item's command; the whole report again: `python3 tools/bench/suite.py report <DATA>` (`--check` compares byte for byte).
