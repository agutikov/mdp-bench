# Version 0.0.1

The reference that later builds are compared with. A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. Mains power, platform profile and governor `performance`, a desktop session running, socket buffers capped by the host at 4 MiB (`net.core.rmem_max`). Nothing was measured over a network, and the full benchmark suite ([the specification](../../docs/specification.md)) was never run on this version.

Measured: the build `0.0.1` of [`tools/builds.toml`](../../tools/builds.toml). The tag `v0.0.1` of the library holds one change of behaviour after it: `stop()` waits until every peer has been sent its closing notice, which acts only while a context closes.

| Page | What it answers |
| --- | --- |
| this one | the quick set: request/response and one way, CPU, tail latency, memory, busy threads |
| [comparison.md](comparison.md) | against framed TCP, raw UDP and SCTP; from a copy in memory to the library |
| [calls.md](calls.md) | every call of the API, large messages, loss, slow consumer, settings, examples, where the engine's time goes |
| [not-kept.md](not-kept.md) | changes of the data path that were tried or considered and not made, with the reason |

## The quick set, 4 KiB (and 16 KiB, 1 MiB)

[quick-set.md](../../docs/quick-set.md), [`quick.toml`](../../tools/bench/quick.toml); six rounds, medians; a unit is a message (one way) or a request with its answer. Both statistics histograms are on, as in every run of the quick set. Take it again: `./run_benchmarks.sh quick BUILD --rounds 6`, or against another build `./run_benchmarks.sh quick BUILD_0.0.1 BUILD --rounds 6`.

| Point | What | A second | CPU ns a unit | p99 us |
| --- | --- | --- | --- | --- |
| `rr-1` | request/response, 4 KiB, 1 request open | 42 867 | 92 216 | 26.6 |
| `rr-64` | request/response, 4 KiB, 64 open | 121 400 | 21 449 | 786 |
| `rr-1024` | request/response, 4 KiB, 1024 open | 213 275 | 16 337 | 7 340 |
| `rr-4096` | request/response, 4 KiB, 4096 open | 208 205 | 16 762 | 23 069 |
| `loss-1` | request/response, 4 KiB, 64 open, 1 % loss | 106 578 | 23 857 | 1 311 |
| `oneway-4k` | one-way 4 KiB, one sender | 412 591 | 8 513 | - |
| `peers-16` | one-way 4 KiB, 16 senders to one receiver | 401 837 | 8 795 | - |
| `mixed` | request/response, 4 KiB, 64 open, beside one 64 MiB transfer | 26 524 | 59 306 | 50 332 |
| `rr-16k` | request/response, 16 KiB (four blocks each way), 64 open | 52 531 | 63 225 | 1 835 |
| `bulk-1m` | one-way 1 MiB, 64 open (second take, alone) | 1.83 GB/s | 1.55 M | - |
| `bulk-1m` | one-way 1 MiB, 64 open (first of two takes) | 1.55 GB/s | 1.70 M | - |
| `oneway-4k-consume` | one-way 4 KiB, one sender, the peers neither write nor read the payload | 1.24 M | 2 231 | - |
| `rr-1024-consume` | request/response, 4 KiB, 1024 open, the peers neither write nor read the payload | 730 338 | 4 242 | - |

Large messages on this host fall now and then into a slow mode, with datagrams sent again on a loopback that loses nothing: both takes of `bulk-1m` are given.

## The quick set, 1 KiB

[`quick_1k.toml`](../../tools/bench/quick_1k.toml). Take it again: `./run_benchmarks.sh quick BUILD --rounds 6 --set tools/bench/quick_1k.toml`.

| Point | What | A second | CPU ns a unit | p99 us |
| --- | --- | --- | --- | --- |
| `rr-1-1k` | request/response, 1 KiB, 1 request open | 56 412 | 63 669 | 29.7 |
| `rr-64-1k` | request/response, 1 KiB, 64 open | 157 134 | 12 831 | 590 |
| `rr-1024-1k` | request/response, 1 KiB, 1024 open | 665 753 | 5 147 | 2 359 |
| `loss-1-1k` | request/response, 1 KiB, 64 open, 1 % loss | 142 579 | 14 309 | 1 180 |
| `oneway-1k` | one-way 1 KiB, one sender | 1.25 M | 3 096 | - |
| `oneway-1k-consume` | one-way 1 KiB, one sender, the peers neither write nor read the payload | 2.84 M | 1 258 | - |
| `oneway-1k-batch-consume` | the same through the batch calls | 3.59 M | 1 093 | - |
| `peers-16-1k` | one-way 1 KiB, 16 senders to one receiver | 1.32 M | 3 079 | - |
| `bulk-1m-1k` | one-way 1 MiB at 1 KiB blocks, 64 open | 1.20 GB/s | 2.23 M | - |

## Against the reference lines

The memory-bus ceilings of a model, and 6 M messages of 1 KiB a second ([ceiling.md](../memory/ceiling.md)): yardsticks, not measured limits.

| Point | Line, a second | Share |
| --- | --- | --- |
| `oneway-4k` | 3.65 M (4 KiB, payload written and read) | 11.3 % |
| `rr-1024` | 1.82 M (4 KiB requests, payload written and read) | 11.7 % |
| `oneway-4k-consume` | 5.47 M (4 KiB, payload not touched) | 23 % |
| `rr-1024-consume` | 2.73 M (4 KiB requests, payload not touched) | 27 % |
| `oneway-1k` | 6.00 M (1 KiB) | 21 % |
| `oneway-1k-consume` | 6.00 M (1 KiB) | 47 % |
| `oneway-1k-batch-consume` | 6.00 M (1 KiB) | 60 % |

## What the statistics histograms cost

`latency_histograms` and `recovery_histograms`, off by default. The same build with and without:

| Point | Histograms on, a second | Off | Off over on | CPU ns a unit, on / off |
| --- | --- | --- | --- | --- |
| `oneway-1k` | 1.26 M | 1.28 M | +1 % | 3 042 / 3 080 |
| `oneway-1k-consume` | 3.00 M | 3.15 M | +5 % | 1 206 / 1 169 |
| `oneway-1k-batch-consume` | 3.66 M | 5.22 M | +43 % | 1 067 / 704 |

## Which thread is busy

Profiles (`tools/profile/profile.py run JOB`). CPUs a thread used while it was recorded (user + system); `perf` saw user space only.

| Job | Point | Data datagrams a second | Engine, requesting or sending side | Engine, answering or receiving side | Busiest other thread |
| --- | --- | --- | --- | --- | --- |
| `oneway_1k_batch_consume_window4096` | one way 1 KiB through the batch calls, payload not touched, 4096 open | 5.20 M | 0.96 (0.40 + 0.55) | 1.01 (0.70 + 0.31) | `peer-rx` of the receiver: 1.00 (0.68 + 0.32) |
| `oneway_1k` | one way 1 KiB, payload written and checked, 1024 open | 1.26 M | 0.65 (0.26 + 0.40) | 0.92 (0.39 + 0.53) | `peer-rx` of the receiver: 1.02 (0.94 + 0.08) |
| `oneway_4k_consume` | one way 4 KiB, payload not touched, 1024 open | 1.23 M | 0.73 (0.23 + 0.50) | 0.63 (0.32 + 0.31) | `peer-rx` of the receiver: 0.59 (0.38 + 0.21) |
| `oneway_senders16` | one way 1 KiB, 16 senders to one receiver | 1.37 M | - | 0.30 (0.16 + 0.14) | `peer-rx` of the receiver: 1.03 (1.02 + 0.00) |
| `reqresp_open64` | 4 KiB request/response, 64 open | 242 124 | 0.54 (0.17 + 0.37) | 0.45 (0.13 + 0.32) | `peer-rx` of the receiver: 0.67 (0.60 + 0.07) |
| `reqresp_open1024` | 4 KiB request/response, 1024 open | 426 613 | 0.67 (0.20 + 0.47) | 0.51 (0.16 + 0.36) | `peer-rx` of the receiver: 1.00 (1.00 + 0.00) |
| `reqresp_open1024_consume` | 4 KiB request/response, 1024 open, payload not touched | 1.41 M | 0.76 (0.30 + 0.46) | 0.73 (0.28 + 0.45) | `peer-rx` of the receiver: 0.51 (0.40 + 0.11) |
| `loss_reqresp_1pct` | 4 KiB request/response, 64 open, 1 % loss | 214 632 | 0.59 (0.20 + 0.39) | 0.46 (0.17 + 0.30) | `peer-rx` of the receiver: 0.61 (0.54 + 0.07) |
| `bulk_1mib_4k_bound7` | one way 1 MiB in 4 KiB blocks, room for 7 messages in reassembly | 171 912 | 0.14 (0.03 + 0.11) | 0.13 (0.06 + 0.07) | `peer-gen` of the sender: 1.01 (0.81 + 0.20) |

Only at one way 1 KiB is an engine a full CPU or near it. Where the peer writes and checks the payload, its own threads are full first. With 64 to 1024 requests open no engine is full.

## Memory of a run

Peak resident memory of all processes of a run together (3 rounds). A context takes and writes its whole `memory_limit` (1 GiB by default); the 16-sender points size it to their peers, and `mixed` runs three processes at 2 GiB each.

| Point | What | GiB |
| --- | --- | --- |
| `rr-1` | request/response, 4 KiB, 1 request open | 1.99 |
| `rr-64` | request/response, 4 KiB, 64 open | 1.99 |
| `rr-1024` | request/response, 4 KiB, 1024 open | 1.99 |
| `rr-4096` | request/response, 4 KiB, 4096 open | 1.99 |
| `loss-1` | request/response, 4 KiB, 64 open, 1 % loss | 1.99 |
| `oneway-4k` | one-way 4 KiB, one sender | 1.99 |
| `peers-16` | one-way 4 KiB, 16 senders to one receiver | 3.62 |
| `mixed` | request/response, 4 KiB, 64 open, beside one 64 MiB transfer | 6.11 |
| `rr-16k` | request/response, 16 KiB (four blocks each way), 64 open | 1.99 |
| `bulk-1m` | one-way 1 MiB, 64 open | 2.00 |
| `oneway-4k-consume` | one-way 4 KiB, one sender, the peers neither write nor read the payload | 1.99 |
| `rr-1024-1k` | request/response, 1 KiB, 1024 open | 1.99 |
| `oneway-1k-consume` | one-way 1 KiB, one sender, the peers neither write nor read the payload | 1.99 |
