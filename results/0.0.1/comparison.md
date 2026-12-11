# MDP 0.0.1 against other transports

A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. The other transports are the programs `tcp_framed`, `udp_mmsg` and `sctp_msg` ([baselines.md](../../docs/baselines.md)), each tuned technique by technique ([TCP](../tcp/README.md), [UDP](../udp/README.md), [SCTP](../sctp/README.md)). Take it again: `tools/bench/ladder_competitors.py take`; the ladder: `tools/bench/ladder.py take`.

## One pair of processes, one way

**Conditions**, the same for every row: 3 rounds of the whole list, one after the other, the first row of a round moving; a window of 3 s after 1 s of warm-up; a rest of 3 s between two runs and the busy share of the CPUs waited on before each run; mains power online, platform profile performance, governor performance x7 at the start, load 2.41 2.50 2.99; a run on which mains power went offline is thrown away and taken again. The library: both processes on CPUs 2,4,6,8, at its defaults, the messages open by size as in [calls.md](calls.md#messages-of-4-kib-and-more-through-every-call) (4096 at 1 KiB). The competitors: the sender on CPU 2, the receiver on CPU 4, one thread each (the CPUs of the library's rows are four; a competitor with one thread a side uses two of them, the CPU a message says what each spends). The **consume form** (`--no-verify`) writes and reads no payload on either side, as the library's consume-only rows; the **verified form** writes and checks the peer's payload (the checksum and the fill, shared with `mdp_peer`, are most of the time of a message there). **CPU ns a message** is the on-CPU time of every thread of both processes in the window over its messages, the loopback's softirq inside it where it runs in the sender's or receiver's context; the raw rows take it from the busy time of the CPU.

**What each gives:**

|  | MDP | `tcp_framed` | `udp_mmsg` | `sctp_msg` |
| --- | --- | --- | --- | --- |
| every message delivered, or an outcome says it was not | yes: once, or an outcome says it was not (a timeout is an unknown outcome) | yes: the kernel retransmits, or the connection fails | **no**: a lost datagram is lost; the receiver counts it | yes: the kernel |
| a message arrives whole | yes | a length of our own in the stream | a header of our own and reassembly | the transport keeps the boundaries |
| a confirmation of each message to its sender | yes: an outcome a message | **no**: the stream's bytes are acknowledged, no message is | **no**: one report of the count at the end | **no**: one report at the end |
| order between messages | none promised | total: one stream, a lost segment holds back every later message | none | per stream |
| flow control | windows and memory limits of its own | the kernel's window | **none**: a faster sender overruns the receiver | the kernel's window |

### 1 KiB

| Who | Row | Messages/s (least..most) | GB/s | CPU ns a message, both sides | sender / receiver | Loss | What the run is | Of 6 M |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| the library | MDP, mdp_calls: send(), poll_events(), receive() | 4.91 M (4.88 M..5.06 M) | 5.03 | 798 | 393 / 404 | - | every message once | 82 % |
| the library | MDP, mdp_calls: claim(), commit(), completed(); take(), release() | 5.38 M (5.35 M..5.52 M) | 5.51 | 625 | 284 / 341 | - | every message once | 90 % |
| the library | MDP, mdp_peer consuming (neither side writes or reads the payload) | 3.10 M (3.00 M..3.13 M) | 3.18 | 1222 | 903 / 319 | - | consume | 52 % |
| the library | MDP, mdp_peer writing and checking the payload | 1.26 M (1.26 M..1.32 M) | 1.29 | 2988 | 1787 / 1201 | - | payload checked | 21 % |
| `tcp_framed` | tcp_framed tuned, consume | 9.90 M (9.80 M..10.26 M) | 10.14 | 165 | 91 / 74 | 0 | consume; labelled `wire rate` (not a goodput claim) | 165 % |
| `udp_mmsg` | udp_mmsg tuned, consume, datagrams of 1024 B | 7.19 M (6.95 M..7.25 M) | 7.36 | 223 | 127 / 96 | 0 (worst run 0.01 %) | consume; labelled `wire rate` (not a goodput claim); `loss_accounting` failed | 120 % |
| `sctp_msg` | sctp_msg, consume | 1.37 M (1.33 M..1.38 M) | 1.40 | 963 | 522 / 441 | 0 | consume; labelled `wire rate` (not a goodput claim) | 23 % |
| `tcp_framed` | tcp_framed tuned, verified | 1.71 M (1.43 M..1.73 M) | 1.75 | 1102 | 579 / 524 | 0 | payload checked; eligible for a goodput claim | 28 % |
| `udp_mmsg` | udp_mmsg tuned, verified, datagrams of 1024 B | 1.58 M (1.34 M..1.63 M) | 1.62 | 1160 | 621 / 539 | 0 | payload checked; eligible for a goodput claim | 26 % |
| `sctp_msg` | sctp_msg, verified | 810.7 k (781.5 k..814.1 k) | 0.83 | 1957 | 1029 / 927 | 0 | payload checked; eligible for a goodput claim | 14 % |
| raw ceiling | raw_tcp: a stream, no framing, no payload (the ceiling of a stream) | 12.99 M (12.84 M..13.24 M) | 13.31 | 129 | 77 / 52 | 0 | no payload, no check | 217 % |
| raw ceiling | raw_mmsg: UDP_SEGMENT 62 datagrams a message and UDP_GRO, no payload (the ceiling of UDP) | 14.52 M (13.69 M..14.53 M) | 14.87 | 120 | 69 / 51 | under 0.01 % | no payload, no check | 242 % |

### 4 KiB

| Who | Row | Messages/s (least..most) | GB/s | CPU ns a message, both sides | sender / receiver | Loss | What the run is |
| --- | --- | --- | --- | --- | --- | --- | --- |
| the library | MDP, mdp_calls: send(), poll_events(), receive() | 2.14 M (1.91 M..2.26 M) | 8.75 | 1705 | 794 / 911 | - | every message once |
| the library | MDP, mdp_calls: claim(), commit(), completed(); take(), release() | 2.32 M (2.14 M..2.34 M) | 9.50 | 1281 | 617 / 664 | - | every message once |
| the library | MDP, mdp_peer consuming (neither side writes or reads the payload) | 1.39 M (1.19 M..1.41 M) | 5.69 | 1951 | 1059 / 892 | - | consume |
| the library | MDP, mdp_peer writing and checking the payload | 419.7 k (405.4 k..422.2 k) | 1.72 | 8391 | 5142 / 3248 | - | payload checked |
| `tcp_framed` | tcp_framed tuned, consume | 3.40 M (2.90 M..3.58 M) | 13.92 | 464 | 243 / 220 | 0 | consume; labelled `wire rate` (not a goodput claim) |
| `udp_mmsg` | udp_mmsg tuned, consume, datagrams of 4096 B | 3.09 M (2.96 M..3.13 M) | 12.67 | 543 | 275 / 268 | 0 (worst run under 0.01 %) | consume; labelled `wire rate` (not a goodput claim); `loss_accounting` failed |
| `sctp_msg` | sctp_msg, consume | 891.6 k (850.9 k..894.5 k) | 3.65 | 1488 | 811 / 678 | 0 | consume; labelled `wire rate` (not a goodput claim) |
| `tcp_framed` | tcp_framed tuned, verified | 449.6 k (432.9 k..455.0 k) | 1.84 | 4206 | 2193 / 2014 | 0 | payload checked; eligible for a goodput claim |
| `udp_mmsg` | udp_mmsg tuned, verified, datagrams of 4096 B | 442.7 k (429.6 k..443.2 k) | 1.81 | 4203 | 2221 / 1982 | 0 | payload checked; eligible for a goodput claim |
| `sctp_msg` | sctp_msg, verified | 315.8 k (306.2 k..316.4 k) | 1.29 | 5350 | 2881 / 2468 | 0 | payload checked; eligible for a goodput claim |
| raw ceiling | raw_tcp: a stream, no framing, no payload (the ceiling of a stream) | 3.62 M (3.33 M..3.65 M) | 14.84 | 485 | 276 / 209 | 0 | no payload, no check |
| raw ceiling | raw_mmsg: UDP_SEGMENT 15 datagrams a message and UDP_GRO, no payload (the ceiling of UDP) | 3.68 M (3.46 M..3.69 M) | 15.06 | 473 | 272 / 201 | under 0.01 % | no payload, no check |

### 64 KiB

| Who | Row | Messages/s (least..most) | GB/s | CPU ns a message, both sides | sender / receiver | Loss | What the run is |
| --- | --- | --- | --- | --- | --- | --- | --- |
| the library | MDP, mdp_calls: send(), poll_events(), receive() | 132.8 k (104.5 k..140.8 k) | 8.70 | 24274 | 11658 / 12616 | - | every message once |
| the library | MDP, mdp_calls: claim_message(), commit_message(), completed(); take(), release() | 137.8 k (130.0 k..138.2 k) | 9.03 | 27580 | 13312 / 14267 | - | every message once |
| the library | MDP, mdp_peer consuming (neither side writes or reads the payload) | 157.5 k (119.4 k..158.0 k) | 10.32 | 24238 | 11744 / 12494 | - | consume |
| the library | MDP, mdp_peer writing and checking the payload | 27.4 k (16.1 k..27.5 k) | 1.80 | 122829 | 75320 / 47509 | - | payload checked |
| `tcp_framed` | tcp_framed tuned, consume | 303.7 k (284.5 k..304.7 k) | 19.90 | 5878 | 2699 / 3179 | 0 | consume; labelled `wire rate` (not a goodput claim) |
| `udp_mmsg` | udp_mmsg tuned, consume, datagrams of 8192 B | 218.0 k (213.9 k..233.5 k) | 14.28 | 8453 | 3875 / 4578 | 13.16 % | consume; labelled `wire rate` (not a goodput claim); `eventual_completion` failed, `loss_accounting` failed |
| `udp_mmsg` | udp_mmsg tuned, consume, datagrams of 64000 B | 209.6 k (201.8 k..216.3 k) | 13.74 | 8329 | 3696 / 4632 | 0 | consume; labelled `wire rate` (not a goodput claim) |
| `sctp_msg` | sctp_msg, consume | 78.8 k (76.9 k..79.2 k) | 5.16 | 12965 | 7672 / 5293 | 0 | consume; labelled `wire rate` (not a goodput claim) |
| `tcp_framed` | tcp_framed tuned, verified | 27.4 k (27.2 k..28.4 k) | 1.80 | 68952 | 35834 / 33117 | 0 | payload checked; eligible for a goodput claim |
| `udp_mmsg` | udp_mmsg tuned, verified, datagrams of 8192 B | 26.6 k (26.6 k..27.5 k) | 1.74 | 70590 | 36804 / 33786 | 0 (worst run 0.20 %) | payload checked; labelled `wire rate` (not a goodput claim); `eventual_completion` failed, `loss_accounting` failed, `unique_delivery` failed |
| `udp_mmsg` | udp_mmsg tuned, verified, datagrams of 64000 B | 27.1 k (26.9 k..27.8 k) | 1.78 | 68942 | 35902 / 33041 | 0 | payload checked; eligible for a goodput claim |
| `sctp_msg` | sctp_msg, verified | 22.5 k (22.4 k..23.0 k) | 1.47 | 75820 | 40801 / 35020 | 0 | payload checked; eligible for a goodput claim |
| raw ceiling | raw_tcp: a stream, no framing, no payload (the ceiling of a stream) | 192.8 k (192.1 k..210.3 k) | 12.64 | 8694 | 5185 / 3509 | 0 | no payload, no check |
| raw ceiling | raw_mmsg: one datagram of 65000 B a message of the kernel, no payload (the ceiling of UDP) | 255.9 k (253.4 k..267.6 k) | 16.77 | 7182 | 3907 / 3274 | 0 (worst run under 0.01 %) | no payload, no check |

### 1 MiB

| Who | Row | Messages/s (least..most) | GB/s | CPU ns a message, both sides | sender / receiver | Loss | What the run is |
| --- | --- | --- | --- | --- | --- | --- | --- |
| the library | MDP, mdp_calls: send(), poll_events(), receive() | 10.2 k (8.8 k..10.7 k) | 10.72 | 329580 | 154206 / 175375 | - | every message once |
| the library | MDP, mdp_calls: claim_message(), commit_message(), completed(); take(), release() | 10.8 k (10.3 k..10.9 k) | 11.28 | 271986 | 129453 / 142532 | - | every message once |
| the library | MDP, mdp_peer consuming (neither side writes or reads the payload) | 5.8 k (2.7 k..9.7 k) | 6.09 | 405963 | 181718 / 224245 | - | consume |
| the library | MDP, mdp_peer writing and checking the payload | 1.7 k (1.7 k..1.7 k) | 1.82 | 1483495 | 778989 / 704506 | - | payload checked |
| `tcp_framed` | tcp_framed tuned, consume | 17.3 k (17.0 k..17.8 k) | 18.11 | 96108 | 42699 / 53409 | 0 | consume; labelled `wire rate` (not a goodput claim) |
| `udp_mmsg` | udp_mmsg tuned, consume, datagrams of 8192 B | 11.1 k (10.9 k..11.7 k) | 11.67 | 164488 | 74896 / 89592 | 36.90 % | consume; labelled `wire rate` (not a goodput claim); `eventual_completion` failed, `loss_accounting` failed |
| `udp_mmsg` | udp_mmsg tuned, consume, datagrams of 64000 B | 13.6 k (7.4 k..17.9 k) | 14.23 | 134186 | 60651 / 73536 | 27.91 % | consume; labelled `wire rate` (not a goodput claim); `eventual_completion` failed, `loss_accounting` failed |
| `sctp_msg` | sctp_msg, consume | 6.5 k (6.5 k..6.8 k) | 6.85 | 202674 | 134525 / 68149 | 0 | consume; labelled `wire rate` (not a goodput claim) |
| `tcp_framed` | tcp_framed tuned, verified | 1.7 k (1.7 k..1.8 k) | 1.80 | 1111479 | 572563 / 538916 | 0 | payload checked; eligible for a goodput claim |
| `udp_mmsg` | udp_mmsg tuned, verified, datagrams of 8192 B | 1.7 k (1.7 k..1.7 k) | 1.75 | 1138498 | 587900 / 550597 | 0 | payload checked; eligible for a goodput claim |
| `udp_mmsg` | udp_mmsg tuned, verified, datagrams of 64000 B | 1.7 k (1.7 k..1.8 k) | 1.79 | 1112082 | 574664 / 537418 | 0 | payload checked; eligible for a goodput claim |
| `sctp_msg` | sctp_msg, verified | 1.5 k (1.5 k..1.5 k) | 1.56 | 1200549 | 651893 / 548656 | 0 | payload checked; eligible for a goodput claim |
| raw ceiling | raw_tcp: a stream, no framing, no payload (the ceiling of a stream) | 10.1 k (10.1 k..10.6 k) | 10.63 | 153752 | 98589 / 55162 | 0 | no payload, no check |

### Who is ahead, and by how much

* **1 KiB**: consume form, the best row of the library (the batch calls) 5.38 M a second (5.51 GB/s, 625 ns of CPU a message), the best competitor (`tcp_framed`) 9.90 M (10.14 GB/s, 165 ns): **the library is 54 % of it**, 90 % of the 6 M line against 165 % for the competitor. Payload written and checked: the library 1.26 M, the best competitor 1.71 M: **74 %**.
* **4 KiB**: consume form, the best row of the library (the batch calls) 2.32 M a second (9.50 GB/s, 1281 ns of CPU a message), the best competitor (`tcp_framed`) 3.40 M (13.92 GB/s, 464 ns): **the library is 68 % of it**. Payload written and checked: the library 419.7 k, the best competitor 449.6 k: **93 %**.
* **64 KiB**: consume form, the best row of the library (`mdp_peer`) 157.5 k a second (10.32 GB/s, 24238 ns of CPU a message), the best competitor (`tcp_framed`) 303.7 k (19.90 GB/s, 5878 ns): **the library is 52 % of it**. Payload written and checked: the library 27.4 k, the best competitor 27.4 k: **100 %**.
* **1 MiB**: consume form, the best row of the library (the batch calls) 10.8 k a second (11.28 GB/s, 271986 ns of CPU a message), the best competitor (`tcp_framed`) 17.3 k (18.11 GB/s, 96108 ns): **the library is 62 % of it**. Payload written and checked: the library 1.7 k, the best competitor 1.7 k: **101 %**.

## The ladder at 1 KiB, from a copy in memory to the library

Messages of 1 KiB, one sender and one receiver, 3 s window after 1 s warm-up, 3 rounds, medians with least and most. Raw programs ([raw-programs.md](../../docs/raw-programs.md)): sender on CPU 2, receiver on 4. `raw_mdp` (the protocol alone, [its tables](../raw_mdp/README.md)): protocol threads on 2 and 4, application threads on 6 and 8. The library: both processes on CPUs 2,4,6,8, 4096 messages open, defaults unless the row says otherwise.

One sender and one receiver. **ns a message** is the time between two messages at that rate (what the slowest stage of the path spends on one); **step** is that time less the time of the level it is read against (the one above it in the table unless a number says otherwise), so a negative step is time saved. **`~` after a step**, here and below: the least..most of the two rows overlap, so the step is not told from the spread of the rounds. **CPU** is what both sides spend on a message, sender / receiver, all their threads; **busiest** the thread that spends most. The reference line (**Of 6 M**) is 6.00 M messages of 1 KiB a second between one pair, 167 ns a message: a goal the data path was built towards, not a limit of the host ([ceiling.md](../memory/ceiling.md)).

| # | Level | Messages/s (least..most) | ns a message | Step, ns | What the step pays for | CPU ns, sender / receiver | Busiest thread, ns | Of 6 M |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | memory: one copy of 1 KiB | 13.38 M (13.31..13.49) | 75 | - |  | 75 / - | - | - |
| 2 | the kernel's UDP path, one datagram of 1044 B a message of the kernel | 1.25 M (1.24..1.26) | 800 | +725 | the socket and the network stack, walked for every datagram | 797 / 557 | - | 21 % |
| 3 | + UDP_SEGMENT, 8 datagrams a message of the kernel | 2.46 M (2.46..2.48) | 407 | -393 | the sender's stack walked once for 8 datagrams | 407 / 322 | - | 41 % |
| 4 | + UDP_GRO | 6.19 M (6.16..6.21) | 162 | -245 | the receiver's stack and queue walked once for them | 161 / 116 | - | 103 % |
| 5 | + 62 datagrams a message instead of 8 | 14.54 M (14.51..14.55) | 69 | -93 | the same trips with the most that fits 64 KiB | 69 / 51 | - | 242 % |
| 6 | the protocol's header written and read, one thread a side | 11.89 M (11.25..11.97) | 84 | +15 | a header a datagram, a copy out of the receive slot, ids recorded by the consumer | 84 / 84 | sender protocol 84 | 198 % |
| 7 | + reliability: the library's windows, confirmations, watermark | 9.21 M (9.17..9.27) | 109 | +25 | keeping what was sent, finding duplicates, confirming, ending | 108 / 97 | sender protocol 108 | 153 % |
| 8 | + an application thread beside the protocol thread, both sides | 8.57 M (8.48..8.59) | 117 | +8 | rings between two threads | 121 / 112 | sender protocol 117 | 143 % |
| 9 | + what the single-message calls cost by their shape | 8.30 M (8.13..8.32) | 121 | +4 | all bytes written and read, a mutex a message, a copy on send, an owned buffer on receive, events | 170 / 198 | sender protocol 120 | 138 % |
| 10 | beside it: the clock read and the statistics added for every datagram | 6.45 M (6.29..6.47) | 155 | +34 | not a step of the library, which reads the clock once a receive call and counts with plain stores | 205 / 198 | sender protocol 155 | 108 % |
| 11 | **the library at its defaults**, a smallest application (mdp_calls) | 5.11 M (5.08..5.12) | 196 | +75 over 9 | everything else the library does | 379 / 389 | receiver app 195 | 85 % |
| 12 | **the library's batch calls**, a smallest application: claim(), commit(), completed(); take(), release() | 5.53 M (5.51..5.58) | 181 | +64 over 8 | what the library does beside the stripped program's two threads | 275 / 333 | receiver mdp-engine 177 | 92 % |
| 13 | the batch calls under mdp_peer, which neither writes nor reads the payload | 5.35 M (5.31..5.36) | 187 | +6 | ids stamped and checked, one clock read a batch, latency of one message in 64 | 320 / 368 | receiver mdp-engine 185 | 89 % |
| 14 | the library under mdp_peer, which neither writes nor reads the payload | 3.19 M (3.19..3.26) | 313 | +118 over 11 | another application: a generator, a consumer and an event thread with their own bookkeeping | 895 / 309 | sender peer-evt 305 | 53 % |
| 15 | + both histograms, as the sweeps and the quick set run | 3.05 M (3.05..3.32) | 328 | +15 ~ | latency and recovery measured per message | 891 / 335 | sender peer-evt 301 | 51 % |
| 16 | mdp_peer writing and checking the payload | 1.30 M (1.29..1.31) | 767 | +454 over 14 | the application's work on 1 KiB, both ends | 1824 / 1209 | receiver peer-rx 756 | 22 % |
| 17 | request/response under mdp_peer, consuming (requests/s: two messages each) | 1.66 M (1.64..1.69) | 602 | +289 over 14 | a message back for every message | 1196 / 766 | sender mdp-engine 410 | 28 % |

**The 196 ns a message of the library at its defaults** (smallest application): 69 the kernel's path; +40 the header, a copy and reliability (one thread a side); +8 two threads a side instead of one; +4 what the single-message calls cost by their shape; **+75 that the stripped program does not reproduce**: what the library does beyond all of the above. The busiest thread of that row: receiver app 195 ns on CPU a message ([where the receiver's engine spends its time](calls.md#where-the-librarys-time-goes-the-engine-of-the-receiving-side)).

**Row 1 is the rate of one core**, not of the memory: what the memory gives a copy of 1 KiB, by one thread and by all of them, and what limits the one thread, is in [the memory measurements](../memory/README.md), which also read the 6 M line against it.
