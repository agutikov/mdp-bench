# The quick set

Eleven points of existing sweeps (and a twelfth that is taken by name), each with its own short window, taken in one pass of about a minute and three quarters, for the days when
the full suite is more than a question needs. Its numbers are **orientation only**: short windows, one repeat per round, never
results; what is to be quoted is re-taken by the full suite (`./run_benchmarks.sh all`).

**4 KiB is mandatory.** The message size of every point whose purpose is not another size is 4 KiB, with 4 KiB blocks (a
request is one datagram, the primary workload). The three points whose purpose is another size say so below.

## The command

```
./run_benchmarks.sh quick BUILD                  # one build: one pass over the eleven points, a table of eleven rows
./run_benchmarks.sh quick BUILD_A BUILD_B        # two builds, interleaved point by point: delta and spread per row
        [--rounds N] [--out DIR] [--only IDS] [--target POINT[:METRIC]] [--thresholds FILE]
./run_benchmarks.sh quick --report DIR           # the page of a directory again
./run_benchmarks.sh quick --derive DIR... --out FILE   # the keep thresholds from takes of a build against itself
```

`BUILD` is a build folder of `tools/builds.py make` (`python3 tools/builds.py show BUILD` says what it was built from). The
runs are the runner's own: the same processes, collectors, run record and flags as a sweep's, with the point's window and the
flag `quick_override`. The directory holds `a/` (and `b/`) with the run folders, `quick.json` (the builds, the host state before
and after, the seconds each round took, the pairs and their order) and `quick.md` (the page).

A pass of one build is one round. Two builds take every point on both, back to back, in the order `ab` or `ba` that flips with
the round plus the number of the point, so a drift that is linear in time cancels within the pairs; **a round of two builds is
two passes**. The suite's own `quick` scale (`all --scale quick`) is another thing: a smoke pass over every sweep, never read
for numbers.

## The points

Each point is a point of the sweep named, with the parameters of the sweep, the variant `unoptimized`, and what the last
column says. `warm-up` is inside the window, as in a sweep file. The reductions against the sweep: one repeat per round, the window
shown (the sweep's is 10 s with 2 s of warm-up, 20 s with 4 s for `msgsize_bulk`), and where a column says so a parameter.

| Point | Sweep and value | Window | Metrics read | What it exercises | Differs from the sweep |
| --- | --- | --- | --- | --- | --- |
| `rr-1` | `reqresp_outstanding_mtu9000`, 1 open | 8 s | requests/s, CPU per request, round trip p50, p99, p99.9 | idle sleep, the latency of one request | window |
| `rr-64` | the same, 64 open | 7 s | the same | the timer path and wake-ups at a modest depth | window |
| `rr-1024` | the same, 1024 open | 7 s | the same | the primary workload's rate | window |
| `rr-4096` | the same, 4096 open | 7 s | the same | the largest window: id lookup, windows | window |
| `loss-1` | `reqresp_loss`, 1 % loss | 7 s | the same | the retransmission timer, recovery | window |
| `oneway-4k` | `msgsize_iops`, 4 KiB | 7 s | messages/s, CPU per message | one sender's send and receive path | window; 4 KiB with 4 KiB blocks (the sweep ends at 1 KiB with 1 KiB blocks); 1024 open (the sweep's 4096 open fail `bounded_memory` in about half of the runs of a window this short, while the sender's queue is still filling, and run slower) |
| `peers-16` | `peers_iops`, 16 senders, 4 KiB | 7 s | the same | peer lookup, locks; 64 senders is not in the set (it fails `bounded_memory` in every run) | window; 4 KiB with 4 KiB blocks (the sweep has 1 KiB) |
| `mixed` | `reqresp_mixed_transfer_64mib`, 64 open beside one 64 MiB transfer | 7 s | requests/s, CPU per request, round trip percentiles | small messages between the blocks of a large one | window |
| `rr-16k` | `reqresp_size`, 16 KiB (four blocks each way), 64 open | 7 s | the same | a message of several blocks both ways (another size by purpose) | window |
| `bulk-1m` | `msgsize_bulk`, 1 MiB, 64 open | 6 s | payload GB/s, CPU per message | reassembly, large messages (another size by purpose) | window; 4 KiB blocks (the sweep has 1 KiB); 64 open: the sweep's 4096 messages open fill 4 GiB of the sender's queue and a short run ends inside that fill (`bounded_memory` fails and the drain alone takes seconds) |
| `oneway-4k-consume` | `msgsize_iops`, 4 KiB | 5 s | messages/s, CPU per message | the library's machinery bounded by the kernel transport: neither peer writes or reads the payload | as `oneway-4k`; both peers run `--consume-only`; window |
| `rr-1024-consume` | `reqresp_outstanding_mtu9000`, 1024 open; **optional**: not in the pass, taken by `--only rr-1024-consume` | 5 s | requests/s, CPU per request | the primary workload without the peers' work on the payload | both peers run `--consume-only`; window |

### The consume-only points

The two points `oneway-4k-consume` and `rr-1024-consume` take the same sweep points as `oneway-4k` and `rr-1024` with the sweep parameter `consume_only = "on"`, which
gives both peers `mdp_peer --consume-only` ([peer.md](peer.md)): the sender hands the library a buffer it does not write, the receiver counts the messages the library
delivers and does not read a byte of them, so what is measured is the library's own work bounded by the kernel's transport. The other points keep the writing and
verifying peer, and so does `tools/invariance/equal.py`.

What these points do **not** check, and what they do:

| | At a consume-only point |
| --- | --- |
| integrity of the bytes, unique delivery by sequence number | not checked (`integrity` and `unique_delivery` are `unavailable`; the run's rate is a "wire rate", never a goodput) |
| the messages | counted: sent = confirmed by the receiver's library, received = counted + end markers, the drain waits until the receiver has counted as many messages as the sender's end marker announced |
| round trip percentiles | none (a message carries no timestamp); the point reads rate and CPU |
| memory, clock, library failure | judged as everywhere |

The request/response point is the optional one because the pass of the eleven points is at the budget: a twelfth window of 5 s and its run's overhead
would be another 7.3 s.

`CPU per request` (or per message) is the CPU of every process of the run, user and system, over the units sent: the quantity of
the sweeps' `cpu_ns_per_unit`. A round-trip percentile has the width of a histogram bucket, 12.5 %.

The set holds to its budget by a computed bound, not by a clock: the windows plus the overhead of each run (`run_overhead_s`,
`process_overhead_s` in `tools/bench/quick.toml`) must come to at most `budget_s`, which `tests/bench/test_quick.py` checks.
Measured, the pass is in "Measured cost" below.

## An example, with the numbers computed

Two builds, A the build before a change and B the build with it, five rounds, the point `rr-1024`, requests per second of each
round (A, B): (147 000, 151 000), (146 000, 150 000), (148 000, 149 000), (147 500, 152 000), (146 500, 150 500).

* The medians are 147 000 and 150 500: the delta is 150 500 / 147 000 - 1 = **+2.4 %**.
* The ratios within the pairs are 1.027, 1.027, 1.007, 1.031 and 1.027: the least 1.007, the largest 1.031 (shown as `1.007 .. 1.031`).
* The threshold of that metric at that point is read from `tools/bench/quick_thresholds.toml`, at least the noise bound of the
  class. With 5.0 % the delta is `within`; with 2.0 % and a floor of 1.0 % it would be `better, beyond 2 %`.
* The page prints one such line per point and metric, and lists every `worse, beyond` row. `--target rr-1024` asks for the keep
  rule on that point: **kept** when the target's primary metric is `better, beyond` its threshold and no rate (`messages_per_s`,
  `payload_gbytes_per_s`) of a throughput point is `worse, beyond` its own. The aim is throughput: CPU, round trips, and the rates of
  the points with so few requests open that the rate is the inverse of a round trip (`latency = true` in the set file: `rr-1`, `rr-64`)
  are reported and decide nothing. The exit status follows the same rule.

A pass of one build prints the same rows with the median of the rounds, the least and largest, and the spread (largest minus
least, over the median) instead of the delta.

## Thresholds

`tools/bench/quick_thresholds.toml` holds, per point and metric, the keep threshold the page judges a delta against: twice the
largest spread of the pair ratios (largest minus least, in percent) seen when a build is taken against itself
(`quick BUILD BUILD --rounds N`, then `quick --derive DIR... --out FILE`), and never below the noise bound of the point's class in
`results/noise.json` (a round-trip percentile: not below 12.5 %, the width of a histogram bucket). A point and metric the file does not
list is judged against that floor and the page says so. The file in the tree is made of three kinds of take of a build against itself, six rounds each, kept in `results/build-pair/quick-set/`:
`unoptimized-peer` (ten points) and `consume-only-self` (all twelve), taken before the receiver window's ring, and `merged-self` (all twelve), taken on the library as it is at the commit
of this file. For every point but the two consume-only ones the threshold is the larger of the three (`quick --derive` of each take; the nine thresholds the second take moved, and the eleven the third
moved: `rr-64` p99.9 18.5 to 29.7 %, `rr-1024` p99.9 35.4 to 47.2 %, `loss-1` rate 5.0 to 14.3 %, `oneway-4k` CPU 2.5 to 3.5 %, `peers-16` rate 62.1 to 68.4 %, `mixed` rate 43.5 to 54.3 % and p99 0 to 1 684.8 %,
`rr-16k` CPU 4.9 to 8.8 % and p99.9 27.6 to 42.2 %, `bulk-1m` CPU 3.5 to 4.3 % and rate 4.9 to 8.0 %; the 1 684.8 % is one round in six in which the tail of `mixed` was seventeen times as long: that point
cannot decide that metric, as `rr-4096`'s p99.9 cannot). The two consume-only points are those of nine takes of six rounds of the merged library against itself (`merged-self-consume/1` .. `9`, 54 pairs,
`quick --derive` of the nine run directories), because the state they were taken on changed: **`oneway-4k-consume` rate 45.4 % (the largest spread of a take, 22.7 %, is one round in which one side ran about
a fifth below the other: a stall: the slowest runs of the nine takes, 430 000 to 452 000 against a median of 487 000 a second, have an interval of 100 ms in which the receiver was handed nothing), CPU 11.7 %; `rr-1024-consume` rate 10.9 %, CPU 8.5 %** (before: 2.6, 4.3, 3.0 and 1.5 %, all under the 6 % floor, from one take of six pairs).
The rate of `oneway-4k-consume` is a weak detector by its own spread, like `peers-16` and `mixed`: only an effect of the size of the one that the library's own span or timeout gives (+26 to +33 %) shows there; its CPU and
`rr-1024-consume` are the points to read for a smaller one. Two points are weak detectors by their own spread: `peers-16` (16 senders on one set of CPUs) and `mixed` (a transfer in the
way of the requests) move by tens of percent between runs, so only a large effect shows there.

## Other datagram sizes

The points above send datagrams of 4 KiB. A change of what happens to a datagram in the kernel is also taken at 1 KiB datagrams (a path of MTU 1500) and 8 KiB
datagrams (MTU 9000): `tools/bench/quick_datagram_sizes.toml`, six points (one-way, one-way consume-only and request/response of each size), with thresholds of
their own, from one take of a build against itself of six rounds (`results/build-pair/quick-set/datagram-sizes-self`). One take is a thin basis: a spread seen
once may be wider the next time, and a delta near a threshold is retaken.

    ./run_benchmarks.sh quick BUILD_A BUILD_B --rounds 6 --out DIR --set tools/bench/quick_datagram_sizes.toml --thresholds tools/bench/quick_thresholds_datagram_sizes.toml

A third set has one point, `peers-16` with a window of 30 s (`tools/bench/quick_peers_long.toml`): in the 7 s above the run ends while the sender's queue and the
confirmation entries are still filling, `bounded_memory` then fails in some runs of an unchanged library, and the long window tells that from memory that keeps growing.

A fourth set reads the batch calls (`tools/bench/quick_batch.toml`): the one-way 1 KiB point with the peers neither writing nor reading the payload, 4096
messages open, once through `send()` and `receive()` and once through `claim()`, `commit()`, `take()` and `release()` (`mdp_peer --api batch`, the sweep parameter
`api`). A build before the batch calls cannot take the second point, so the set is for one build, given twice; it has no thresholds of its own and judges nothing.

    ./run_benchmarks.sh quick BUILD BUILD --rounds 6 --out DIR --set tools/bench/quick_batch.toml

A fifth set is the points at 1 KiB messages with 1 KiB blocks, the library's default block (`tools/bench/quick_1k.toml`): request/response with 1, 64 and 1024
open and under loss, one-way from one sender and from 16, and 1 MiB. A change of how the receiving engine takes small datagrams is read there; it has no
thresholds of its own, so the page judges by the floors, and the 1 MiB point is bimodal (its rate follows whether the socket buffer overflowed): it needs
many rounds.

    ./run_benchmarks.sh quick BUILD_A BUILD_B --rounds 4 --out DIR --set tools/bench/quick_1k.toml

## Measured cost

Re-taken by `./run_benchmarks.sh quick BUILD --out DIR` (the seconds of every round are in the take's table of `quick.md` and in
`quick.json`); a build of the library with the peer as it is at this commit. The computed bound the test holds is 103.5 s (windows
75 s, 2.3 s of overhead per run, 0.2 s per process beyond two) against the budget of 105 s.

| What | Seconds | Taken |
| --- | --- | --- |
| a pass of one build, the eleven points, runs' start and end included | 97.4 (110.4 in a first pass of the same build, taken with the desktop busier; the ten points of the set before the eleventh took 91.4) | `quick BUILD` |
| a round of two builds (two passes, interleaved), the eleven points and the optional one | 208.3 to 221.5 (six rounds) | `quick BUILD_A BUILD_B --only ALL --rounds 6` |

The budget is 100 s for **one pass of one build**; an A/B round is two builds and so two passes. The passes were taken with nothing
else of the work running; the host state of each take (mains power, profile, governor, load) is in its page, and a number taken off
mains power is labelled so there.
