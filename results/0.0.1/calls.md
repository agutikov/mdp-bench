# MDP 0.0.1: what each call and setting costs

A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. Take it again: `tools/bench/ladder.py take`. The tables read against the same 6 M messages of 1 KiB a second ([comparison.md](comparison.md#the-ladder-at-1-kib-from-a-copy-in-memory-to-the-library)).

## Every API of the library, and what it costs

**On the data path** (`mdp_calls`: two processes, 1 KiB one way, 4096 messages not completed, every message delivered once; each row changes one thing of the first). No API is the default one: which to use is the application's decision, and each is read against the same line.

| What the application calls | Messages/s (least..most) | Step, ns | CPU ns, sender / receiver | of it the application's threads | Calls a message, sender / receiver | Of 6 M |
| --- | --- | --- | --- | --- | --- | --- |
| send(), outcomes by poll_events() waiting, receive() of up to 256 waiting | 5.11 M (5.08..5.12) | - | 379 / 389 | 195 / 195 | poll_events 0.0079, send 1 / receive 0.0064 | 85 % |
| send_batch() of 62 | 5.13 M (5.05..5.17) | -1 ~ | 377 / 388 | 194 / 195 | poll_events 0.0077, send 0.016 / receive 0.0072 | 85 % |
| send() to a list of one peer | 5.13 M (5.08..5.18) | -1 ~ | 377 / 388 | 194 / 194 | poll_events 0.0079, send 1 / receive 0.0068 | 85 % |
| outcomes by poll_events() polling | 5.14 M (5.07..5.18) | -1 ~ | 377 / 386 | 194 / 193 | poll_events 2.9, send 1 / receive 0.0072 | 86 % |
| outcomes by message_state() of the oldest | 4.84 M (4.82..4.86) | +11 | 400 / 410 | 206 / 205 | message_state 3.2, send 1 / receive 0.0074 | 81 % |
| outcomes by message_states() of the 62 oldest | 4.86 M (4.85..4.88) | +10 | 399 / 408 | 205 / 205 | message_states 0.25, send 1 / receive 0.0073 | 81 % |
| receive() polling | 4.99 M (4.96..5.08) | +5 ~ | 387 / 399 | 199 / 200 | poll_events 0.0079, send 1 / receive 0.6 | 83 % |
| receive() of one message a call | 5.19 M (5.12..5.26) | -3 | 363 / 384 | 182 / 193 | poll_events 0.0051, send 1 / receive 1 | 86 % |
| with a packet filter that lets everything through (config::filter) | 4.98 M (4.93..4.99) | +5 | 379 / 400 | 190 / 201 | poll_events 0.0056, send 1 / receive 0.0089 | 83 % |
| with the message trace (message_trace_capacity=65536) | 4.80 M (4.76..4.83) | +13 | 403 / 414 | 207 / 208 | poll_events 0.013, send 1 / receive 0.0054 | 80 % |
| with checksum=crc32c | 4.63 M (4.60..4.64) | +20 | 417 / 430 | 214 / 216 | poll_events 0.0079, send 1 / receive 0.011 | 77 % |
| with stats_snapshot() every millisecond on both sides | 5.04 M (5.03..5.06) | +3 | 382 / 394 | 196 / 197 | poll_events 0.0078, send 1, stats_snapshot 0.00019 / receive 0.0071, stats_snapshot 0.00011 | 84 % |
| claim() and commit() of 62, outcomes by completed(), receive() as the first row | 5.28 M (5.24..5.35) | -6 | 353 / 377 | 174 / 189 | claim 0.016, commit 0.016, completed 0.0088 / receive 0.0061 | 88 % |
| send() as the first row, receiving by take() and release() | 5.31 M (5.27..5.31) | -7 | 338 / 366 | 161 / 179 | poll_events 0.0039, send 1 / release 0.28, take 0.28 | 88 % |
| claim(), commit(), completed(); take(), release() | 5.53 M (5.51..5.58) | -15 | 275 / 333 | 107 / 155 | claim 0.016, commit 0.016, completed 0.0084 / release 0.27, take 0.27 | 92 % |
| the same with checksum=crc32c | 4.93 M (4.91..4.96) | +7 | 308 / 392 | 116 / 191 | claim 0.016, commit 0.016, completed 0.0085 / release 0.32, take 0.32 | 82 % |
| the batch calls with max_data_datagrams_per_peer=248 (the default is 62) | 5.73 M (5.72..5.75) | -21 | 265 / 320 | 102 / 148 | claim 0.016, commit 0.016, completed 0.0081 / release 0.24, take 0.24 | 95 % |

**Beside the data path** (`mdp_calls --idle`: one call at a time on a context with one connected peer and no traffic; the median of 3 takes):

| `mdp::context` and the batch objects | ns a call | With |
| --- | --- | --- |
| `context(cfg)` | 59646100 | socket, buffers |
| `start()` | 35000 | the engine thread |
| `stop(drain_timeout)` | 112248 | timeout 0, no peer: join the thread |
| `~context()` | 1660910 | after stop() |
| `local_endpoint()` | 2.1 | - |
| `incarnation()` | 1.8 | - |
| `failed()` | 9.3 | - |
| `last_error()` | 10 | no error |
| `peer_count()` | 9.7 | 1 peer |
| `peer(id)` | 30 | - |
| `peers(which)` | 42 | all, 1 peer |
| `stats_snapshot()` | 286 | 1 peer |
| `message_trace(out)` | 2.2 | no trace kept |
| `receive(out, max, timeout)` | 13 | timeout 0, nothing there |
| `poll_events(out, max, timeout)` | 11 | timeout 0, nothing there |
| `message_state(peer, id)` | 20 | a delivered id |
| `message_states(peer, ids)` | 358 | 62 delivered ids |
| `message_states(peer)` | 22674 | 4096 tracked messages |
| `connect(address)` | 1544 | already connected |
| `disconnect(peer)` | 1563 | with the connect(address) that takes it back |
| `blacklist(address, blocked)` | 30 | a block and its removal, one call of each |
| `reset_peer(address)` | 10456 | a new run toward the peer |
| `open_sender(peer)` | 73 | - |
| `batch_sender::~batch_sender()` | 41 | no slot held |
| `open_receiver()` | 12761 | - |
| `batch_receiver::~batch_receiver()` | 74 | no view held |
| `batch_sender::capacity()` | 1.8 | - |
| `batch_sender::peer()` | 2.0 | - |
| `batch_sender::claim(want)` | 2.8 | 62 slots held already |
| `batch_sender::commit(n)` | 2.4 | 0 slots |
| `batch_sender::completed(out, timeout)` | 2.8 | timeout 0, nothing awaited |
| `batch_receiver::take(max, timeout)` | 12 | timeout 0, nothing there |
| `batch_receiver::release(n)` | 11 | nothing held |
| `batch_receiver::held()` | 1.9 | - |
| `batch_sender::claim_message(bytes)` | 118 | 8 blocks, claimed and given back |
| `message_claim::~message_claim()` | 88 | 8 blocks, not committed |
| `batch_sender::commit_message(c, bytes)` | 1470 | 8 blocks, one message, its claim made before |
| `linearize(v, out)` | 71 | 8 blocks, into the application's buffer |
| `batch_sender::claim_message(bytes)` | 379 | 256 blocks, claimed and given back |
| `message_claim::~message_claim()` | 106 | 256 blocks, not committed |
| `batch_sender::commit_message(c, bytes)` | 1183 | 256 blocks, one message, its claim made before |
| `linearize(v, out)` | 4584 | 256 blocks, into the application's buffer |
| `message_claim::blocks()` | 0.9 | - |
| `message_claim::size()` | 0.9 | - |
| `message_claim::operator bool()` | 0.9 | - |
| `stop(drain_timeout)` | 57296 | 1 s, one peer, nothing pending: the closing sequence |
| `stop(network_timeout, application_timeout)` | 66284 | 1 s each, one peer, nothing pending |

The hooks of the configuration: `filter` is the row above; `on_error`, `on_peer_evicted`, `on_peer_restarted` and `mtu_source` are called on events and are not on the data path, **not measured**. The functions of `config` and the free functions (`resolve`, `to_string`) are setup, not measured.

## Messages of 4 KiB and more, through every call

`mdp_calls --size S --block B`: two processes over the loopback, one way, 3 rounds of 3 s; the messages open at a time are by size (`LARGE` of `tools/bench/ladder_levels.py`; in each point's `--window`). **Copies** are what the library copied a message, from its own statistics (`copies.*`), as times the message's size: the copy in of `send()` / the placement of each received datagram into a block / the copy out of `receive()` / `linearize()`. **Step** is the time between two messages less that of row a of the point. **Of one copy** is the step over the time one thread takes to copy a message of this size through 256 MiB (the memory rung, `raw_mem copy`; not taken at 8 KiB).

### 4 KiB, block size 4 KiB (one datagram, 1024 messages open)

| Row | Calls | Messages/s (least..most) | GB/s | ns a message | Step, ns | Of one copy (318 ns) | Copies: in / placed / out / linearized | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | send(), poll_events(), receive() | 2.11 M (2.00..2.15) | 8.63 | 475 | - | - | 1.00 / 1.00 / 1.00 / 0.00 | 737 / 922 | receiver mdp-engine 467 |
| b | send(), poll_events(), take(), release() | 2.23 M (2.21..2.24) | 9.11 | 449 | -25 | -0.08 | 1.00 / 1.00 / 0.00 / 0.00 | 749 / 749 | receiver mdp-engine 435 |
| c | claim(), commit(), completed(), receive() | 2.11 M (1.98..2.19) | 8.66 | 473 | -2 ~ | -0.01 | 0.00 / 1.00 / 1.00 / 0.00 | 687 / 912 | receiver mdp-engine 462 |
| d | claim(), commit(), completed(), take(), release() | 2.22 M (2.14..2.39) | 9.08 | 451 | -24 ~ | -0.07 | 0.00 / 1.00 / 0.00 / 0.00 | 495 / 591 | receiver mdp-engine 440 |

### 8 KiB, block size 8 KiB (one datagram, 512 messages open)

| Row | Calls | Messages/s (least..most) | GB/s | ns a message | Step, ns | Of one copy (not taken) | Copies: in / placed / out / linearized | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | send(), poll_events(), receive() | 0.933 M (0.927..1.09) | 7.64 | 1072 | - | - | 1.00 / 1.00 / 1.00 / 0.00 | 1177 / 2019 | receiver app 1069 |
| b | send(), poll_events(), take(), release() | 1.41 M (1.40..1.42) | 11.53 | 710 | -362 | - | 1.00 / 1.00 / 0.00 / 0.00 | 1299 / 1381 | sender app 699 |
| c | claim(), commit(), completed(), receive() | 0.937 M (0.931..1.28) | 7.68 | 1067 | -5 ~ | - | 0.00 / 1.00 / 1.00 / 0.00 | 955 / 2005 | receiver app 1063 |
| d | claim(), commit(), completed(), take(), release() | 1.40 M (1.39..1.41) | 11.50 | 713 | -360 | - | 0.00 / 1.00 / 0.00 / 0.00 | 1274 / 1391 | receiver app 707 |

### 64 KiB, block size 8 KiB (8 blocks, 64 messages open)

| Row | Calls | Messages/s (least..most) | GB/s | ns a message | Step, ns | Of one copy (5110 ns) | Copies: in / placed / out / linearized | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | send(), poll_events(), receive() | 0.129 M (0.125..0.147) | 8.48 | 7729 | - | - | 1.00 / 1.00 / 1.00 / 0.00 | 11507 / 12759 | receiver app 6458 |
| b | send(), poll_events(), take(), release() | 0.159 M (0.159..0.160) | 10.44 | 6278 | -1451 | -0.28 | 1.00 / 1.00 / 0.00 / 0.00 | 11592 / 12284 | sender app 6229 |
| e | claim_message(), commit_message(), completed(), receive() | 0.118 M (0.100..0.127) | 7.71 | 8498 | +769 ~ | +0.15 | 0.00 / 1.00 / 1.00 / 0.00 | 13690 / 14853 | receiver app 7546 |
| f | claim_message(), commit_message(), completed(), take(), release() | 0.137 M (0.134..0.139) | 8.99 | 7288 | -441 ~ | -0.09 | 0.00 / 1.00 / 0.00 / 0.00 | 13330 / 14326 | receiver app 7266 |
| g | row f, then linearize() into the application's buffer | 0.136 M (0.136..0.138) | 8.91 | 7354 | -375 ~ | -0.07 | 0.00 / 1.00 / 0.00 / 1.00 | 13271 / 14479 | receiver app 7342 |

### 64 KiB, block size 4 KiB (16 blocks, 64 messages open)

| Row | Calls | Messages/s (least..most) | GB/s | ns a message | Step, ns | Of one copy (5110 ns) | Copies: in / placed / out / linearized | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | send(), poll_events(), receive() | 0.109 M (0.107..0.117) | 7.12 | 9200 | - | - | 1.00 / 1.00 / 1.00 / 0.00 | 14200 / 14891 | receiver app 7590 |
| b | send(), poll_events(), take(), release() | 0.133 M (0.133..0.134) | 8.73 | 7503 | -1697 | -0.33 | 1.00 / 1.00 / 0.00 / 0.00 | 14055 / 14555 | sender app 7465 |
| e | claim_message(), commit_message(), completed(), receive() | 0.107 M (0.090..0.117) | 7.01 | 9343 | +144 ~ | +0.03 | 0.00 / 1.00 / 1.00 / 0.00 | 16266 / 17402 | receiver app 8872 |
| f | claim_message(), commit_message(), completed(), take(), release() | 0.116 M (0.116..0.118) | 7.62 | 8596 | -603 ~ | -0.12 | 0.00 / 1.00 / 0.00 / 0.00 | 15945 / 16854 | receiver app 8564 |
| g | row f, then linearize() into the application's buffer | 0.117 M (0.116..0.117) | 7.67 | 8545 | -655 ~ | -0.13 | 0.00 / 1.00 / 0.00 / 1.00 | 15645 / 16742 | receiver app 8493 |

### 1 MiB, block size 4 KiB (256 blocks, 8 messages open)

| Row | Calls | Messages/s (least..most) | GB/s | ns a message | Step, ns | Of one copy (82244 ns) | Copies: in / placed / out / linearized | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | send(), poll_events(), receive() | 8877 (8067..8929) | 9.31 | 112651 | - | - | 1.00 / 1.00 / 1.00 / 0.00 | 184164 / 195029 | receiver mdp-engine 108857 |
| b | send(), poll_events(), take(), release() | 9147 (9140..9179) | 9.59 | 109322 | -3329 | -0.04 | 1.00 / 1.00 / 0.00 / 0.00 | 182597 / 160438 | receiver mdp-engine 108679 |
| e | claim_message(), commit_message(), completed(), receive() | 8883 (7950..8885) | 9.31 | 112579 | -72 ~ | -0.00 | 0.00 / 1.00 / 1.00 / 0.00 | 149836 / 196070 | receiver mdp-engine 109248 |
| f | claim_message(), commit_message(), completed(), take(), release() | 9022 (8992..9067) | 9.46 | 110840 | -1811 | -0.02 | 0.00 / 1.00 / 0.00 / 0.00 | 148398 / 161955 | receiver mdp-engine 110219 |
| g | row f, then linearize() into the application's buffer | 8839 (8784..8853) | 9.27 | 113135 | +484 ~ | +0.01 | 0.00 / 1.00 / 0.00 / 1.00 | 150437 / 200613 | receiver mdp-engine 112433 |

### 1 MiB, block size 8 KiB (128 blocks, 8 messages open)

| Row | Calls | Messages/s (least..most) | GB/s | ns a message | Step, ns | Of one copy (82244 ns) | Copies: in / placed / out / linearized | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a | send(), poll_events(), receive() | 9644 (9322..0.011) | 10.11 | 103695 | - | - | 1.00 / 1.00 / 1.00 / 0.00 | 147191 / 166523 | receiver mdp-engine 93710 |
| b | send(), poll_events(), take(), release() | 0.011 M (0.011..0.011) | 11.69 | 89737 | -13958 | -0.17 | 1.00 / 1.00 / 0.00 / 0.00 | 158894 / 140167 | receiver mdp-engine 89121 |
| e | claim_message(), commit_message(), completed(), receive() | 0.011 M (9925..0.011) | 11.05 | 94892 | -8803 ~ | -0.11 | 0.00 / 1.00 / 1.00 / 0.00 | 109286 / 156529 | receiver mdp-engine 92386 |
| f | claim_message(), commit_message(), completed(), take(), release() | 0.011 M (0.011..0.011) | 11.62 | 90245 | -13450 ~ | -0.16 | 0.00 / 1.00 / 0.00 / 0.00 | 125915 / 138864 | receiver mdp-engine 89771 |
| g | row f, then linearize() into the application's buffer | 0.010 M (0.010..0.011) | 10.99 | 95399 | -8296 ~ | -0.10 | 0.00 / 1.00 / 0.00 / 1.00 | 132071 / 181659 | receiver mdp-engine 94600 |

## The library under loss and with a slow consumer

`mdp_calls` as in the table of the APIs, defaults unless the row says otherwise; the rows with loss have the receiver's packet filter. Counts are per million messages delivered, of the whole run.

| What | Messages/s (least..most) | Dropped on purpose | Sent again | of it early | Dropped at a full queue | Every id once |
| --- | --- | --- | --- | --- | --- | --- |
| one data datagram in 100 dropped by the receiver | 0.073 M (0.057..0.083) | 10100 | 10100 | 9986 | 0 | yes |
| the same, early_retransmission_distance=0 | 0.017 M (0.016..0.019) | 10090 | 10090 | 0 | 0 | yes |
| one in 10000 dropped | 4.97 M (4.91..4.97) | 100 | 100 | 100 | 0 | yes |
| the same, early_retransmission_distance=0 | 0.050 M (0.050..0.050) | 100 | 100 | 0 | 0 | yes |
| an application that takes 1 us a message, 16384 open, max_rx_queue=8192 | 0.945 M (0.943..0.945) | 0 | 0 | 0 | 0 | yes |
| the same, confirmation_hold_percent=0 | 0.059 M (0.058..0.060) | 0 | 226313 | 102050 | 226160 | yes |
| the batch calls, one data datagram in 100 dropped | 0.069 M (0.063..0.072) | 10098 | 10100 | 9972 | 0 | yes |
| the batch calls, the slow application above | 0.981 M (0.980..0.981) | 0 | 0 | 0 | 0 | yes |

## The library under mdp_peer, 4096 open

Defaults of the library (both histograms off).

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| one way, the peers neither write nor read the payload | 3.19 M (3.19..3.26) | 313 | - | 895 / 309 | sender peer-evt 305 |
| the same with both histograms on (as the quick set and the sweeps run) | 3.05 M (3.05..3.32) | 328 | +15 ~ | 891 / 335 | sender peer-evt 301 |
| one way, the peers write and check the payload | 1.30 M (1.29..1.31) | 767 | +454 | 1824 / 1209 | receiver peer-rx 756 |
| request/response, 4096 requests open, consuming (requests/s) | 1.66 M (1.64..1.69) | 602 | +289 | 1196 / 766 | sender mdp-engine 410 |
| request/response, writing and checking (requests/s) | 0.745 M (0.740..0.747) | 1343 | +1030 | 2703 / 2079 | receiver peer-rx 1314 |

## The batch calls under mdp_peer (--api batch), 4096 open

Defaults of the library but for the setting a row names.

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| mdp_peer --api batch, consuming | 5.35 M (5.31..5.36) | 187 | - | 320 / 368 | receiver mdp-engine 185 |
| writing and checking the payload | 1.77 M (1.76..1.77) | 565 | +378 | 1104 / 1117 | receiver peer-rx 561 |
| consuming, both histograms on | 3.84 M (3.83..3.86) | 260 | +73 | 500 / 512 | receiver peer-rx 258 |
| consuming, checksum=crc32c | 4.81 M (4.77..4.82) | 208 | +21 | 355 / 410 | receiver mdp-engine 206 |
| consuming, max_data_datagrams_per_peer=248 | 5.50 M (5.45..5.58) | 182 | -5 | 295 / 352 | receiver mdp-engine 180 |

## Messages open, and more CPUs

The base has 4096 open on four CPUs.

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| *read against:* one way, the peers neither write nor read the payload | 3.19 M (3.19..3.26) | 313 | - | 895 / 309 | sender peer-evt 305 |
| 256 messages open | 3.02 M (2.89..3.04) | 331 | +18 | 946 / 334 | sender peer-evt 328 |
| 1024 open | 3.17 M (2.79..3.36) | 315 | +2 ~ | 890 / 334 | sender peer-gen 300 |
| 16384 open (max_enqueued_messages=16384: the default is 8192) | 3.13 M (3.07..3.15) | 319 | +6 | 901 / 326 | sender peer-evt 303 |
| writing, 1024 open | 1.28 M (1.28..1.28) | 781 | +468 | 1877 / 1176 | receiver peer-rx 776 |
| both processes on seven CPUs instead of four | 3.25 M (3.16..3.56) | 307 | -6 ~ | 896 / 610 | receiver peer-rx 306 |

## Another allocator

The allocator is the meson option of `mdp-bench`.

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| *read against:* one way, the peers neither write nor read the payload | 3.19 M (3.19..3.26) | 313 | - | 895 / 309 | sender peer-evt 305 |
| tcmalloc | 3.22 M (3.15..3.39) | 311 | -2 ~ | 872 / 329 | sender mdp-engine 297 |
| jemalloc | 3.59 M (3.43..3.64) | 279 | -34 | 786 / 287 | sender peer-evt 267 |
| mimalloc | 3.30 M (3.26..3.57) | 303 | -10 ~ | 822 / 317 | sender mdp-engine 288 |

## Segmentation and coalescing off

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| *read against:* one way, the peers neither write nor read the payload | 3.19 M (3.19..3.26) | 313 | - | 895 / 309 | sender peer-evt 305 |
| send_segmentation=false | 0.847 M (0.838..0.857) | 1181 | +868 | 1569 / 2202 | receiver peer-rx 1158 |
| receive_coalescing=false | 2.29 M (2.27..2.30) | 437 | +123 | 896 / 503 | sender peer-evt 394 |
| both off | 0.852 M (0.851..0.855) | 1174 | +861 | 1487 / 2202 | receiver peer-rx 1159 |

## Single settings

Each alone against the defaults.

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| *read against:* one way, the peers neither write nor read the payload | 3.19 M (3.19..3.26) | 313 | - | 895 / 309 | sender peer-evt 305 |
| send_wait=no_gather | 3.35 M (3.34..3.42) | 298 | -15 | 775 / 340 | sender peer-gen 273 |
| send_wait_pause=50us | 3.08 M (3.08..3.14) | 325 | +12 | 899 / 323 | sender peer-evt 311 |
| send_wait_pause=500us | 3.17 M (3.14..3.48) | 316 | +2 ~ | 896 / 311 | sender peer-evt 303 |
| send_wait_pause=2ms | 3.28 M (2.95..3.48) | 305 | -8 ~ | 806 / 321 | sender peer-gen 273 |
| receive_gather_pause=50us | 3.32 M (3.23..3.41) | 302 | -11 ~ | 837 / 312 | sender peer-gen 285 |
| receive_gather_pause=200us | 3.24 M (3.21..3.32) | 309 | -4 ~ | 750 / 276 | sender peer-gen 279 |
| receive_gather_pause=1000us | 1.45 M (1.41..1.48) | 690 | +377 | 866 / 356 | sender mdp-engine 398 |
| confirmation_repeat_delay=300ms | 3.26 M (3.12..3.44) | 307 | -6 ~ | 873 / 314 | sender peer-evt 292 |
| max_enqueued_packets=262144 | 3.28 M (3.26..3.46) | 305 | -8 ~ | 878 / 302 | sender peer-evt 300 |
| max_enqueued_packets=524288 | 3.15 M (3.08..3.23) | 317 | +4 ~ | 913 / 315 | sender peer-evt 309 |
| max_data_datagrams_per_peer=32 (the default is 62) | 3.16 M (3.08..3.26) | 317 | +4 ~ | 904 / 314 | sender peer-evt 314 |
| max_data_datagrams_per_peer=248 | 3.11 M (3.07..3.31) | 322 | +9 ~ | 715 / 341 | sender peer-gen 276 |
| checksum=crc32c | 3.47 M (3.19..3.48) | 288 | -25 ~ | 813 / 295 | sender peer-evt 277 |
| max_datagrams_in_flight=0 (no limit; the default is 2048) | 3.28 M (3.14..3.50) | 304 | -9 ~ | 859 / 312 | sender mdp-engine 287 |
| max_datagrams_in_flight=512 | 3.49 M (3.42..3.50) | 286 | -27 | 819 / 294 | sender peer-evt 280 |
| max_datagrams_in_flight=1024 | 3.26 M (3.03..3.28) | 307 | -6 ~ | 886 / 306 | sender peer-evt 302 |
| max_datagrams_in_flight=8192 | 3.06 M (3.00..3.22) | 326 | +13 ~ | 940 / 323 | sender peer-evt 320 |
| watermark_announce_ids=0 (the watermark on the timer only) (19.7 % of the bytes sent again) | 0.041 M (0.041..0.041) | 24159 | +23846 | 1023 / 764 | sender mdp-engine 495 |
| early_retransmission_distance=0 | 3.19 M (3.16..3.21) | 313 | +0 ~ | 901 / 313 | sender peer-evt 306 |
| confirmation_hold_percent=0 | 3.41 M (3.29..3.48) | 293 | -20 | 825 / 299 | sender peer-evt 282 |
| blocks_per_progress_report=0 | 3.31 M (3.04..3.36) | 302 | -11 ~ | 873 / 300 | sender peer-evt 298 |

## Many connections: totals, under other conditions

**Not comparable with the rows above**: sums over many processes, nothing pinned (32 CPUs of the host), 5 s windows, `mdp_peer` consuming, 4096 open a pair or 1024 a sender into one receiver (`tools/profile/probe_pairs.py`, `--config checksum=off`).

| Shape | N | Messages/s in all (least..most) | Bytes sent again, largest share |
| --- | --- | --- | --- |
| independent pairs | 1 | 2.98 M (2.70..3.37) | 0 % |
| independent pairs | 2 | 4.61 M (4.54..5.42) | 0 % |
| independent pairs | 4 | 6.83 M (6.48..7.60) | 0 % |
| independent pairs | 8 | 6.94 M (6.85..9.99) | 0 % |
| senders into one receiver | 1 | 2.99 M (2.89..3.04) | 0 % |
| senders into one receiver | 2 | 4.98 M (4.63..5.23) | 0 % |
| senders into one receiver | 4 | 4.53 M (4.47..4.58) | 0 % |
| senders into one receiver | 8 | 3.97 M (3.88..3.99) | 1.1 % |

## The examples of the library

`echo`, `stream`, `blockfile` and `filecopy` of [`mdp/examples`](../../../mdp/examples/README.md) run as they are against each other on the loopback. **Conditions** (not those of the levels above: these are whole programs): the answering side (the echo server, the stream sink, the blockfile server) on CPUs 2,4, the asking side on 6,8 (the blockfile client, which runs a context and two threads for each of its connections, on 6,8,10,12,14); the block file of 64 MiB and the file of 4 GiB that `filecopy` reads are on a tmpfs (checked before every run: no drive is read or written; the sink of `filecopy` writes to /dev/null); a rest of 15 s before every run; 3 rounds, the figure is the median with the least and the most; the CPU window is the run less 1 s at each end. **CPU** is what all the threads of the process spend on one operation, the asking side / the answering side; **new** is the calls of `operator new` an operation makes, which leaves out what is allocated once.

| Case | One operation | Operations/s (least..most) | Payload GB/s | Read latency p50 / p99 | CPU ns, asking / answering | New, asking / answering |
| --- | --- | --- | --- | --- | --- | --- |
| `echo` | a message sent and its echo received, one at a time | 11.1 k (10.8 k..12.2 k) | - | - | 44809 / 45701 | 3 / 1 |
| `stream` | a message of 1 KiB, 62 to a call | 4.92 M (4.91 M..5.15 M) | 5.04 | - | 288 / 387 | ~0 / ~0 |
| `blockfile` | a read or a write of a block of 4 KiB, 4 connections of 128 outstanding, 70 % reads | 1.39 M (1.36 M..1.43 M) | 5.69 | 351 us / 703 us | 2709 / 1079 | ~0 / ~0 |
| `blockfile-32` | a read or a write of a block of 4 KiB, 4 connections of 32 outstanding (a lighter load) | 404.6 k (402.3 k..406.5 k) | 1.66 | 319 us / 703 us | 4740 / 2564 | - |
| `blockfile-two` | as `blockfile`, two servers with a client each at the same time; the rate is the sum, the CPU that of the first pair | 2.31 M (2.30 M..2.32 M) | 9.45 | 415 us / 703 us | 2726 / 1310 | - |
| `blockfile-simple` | as `blockfile`, the server on `receive()` and `send()` (`blockfile_server_simple`) and the client on the batch calls | 1.28 M (1.26 M..1.32 M) | 5.26 | 351 us / 831 us | 2816 / 1245 | ~0 / 1 |
| `filecopy` | a message of 1 MiB, 256 blocks of 4 KiB: read from a file on a tmpfs into the claimed blocks and written by the sink to /dev/null from the views' blocks | 5.8 k (5.8 k..6.0 k) | 6.08 | - | 317367 / 229874 | ~0 / ~0 |

`chat` is not run: interactive: a terminal screen and typed lines, no load.

## Where the library's time goes: the engine of the receiving side

A profile of the library under `mdp_peer` (one way, consuming, 4096 open, defaults), taken with perf on a build with symbols at **3.27 M** messages a second (305 ns a message); the waits for mutexes and the time inside the two kernel calls are from further runs with a tap on the calls (`tools/profile/cost_split.py`). The engine of the receiver is **not** the thread that spends most on a message in this take. Beside each part of its time, what the stripped program says of the same work.

| Part of the thread's time | Library, ns a message | The stripped program |
| --- | --- | --- |
| inside `recvmmsg` and `sendmmsg` | 57 | 44 ns (its receiving protocol thread) |
| parsing, windows and ids, confirmations | 63 | 61 ns (its receiving protocol thread) |
| copies | 0.3 | in the figure above (it copies each block once) |
| mutexes: taking them and waiting for a held one | 0.6 | adding it alone costs the stripped program +6 ns (a mutex nobody else holds) |
| allocation, free, shared ownership | 0.0 | adding it alone costs the stripped program +82 ns |
| clock reads | 2.3 | adding it alone costs the stripped program +11 ns |
| statistics | 1.7 | adding it alone costs the stripped program +25 ns |
| signalling a waiting thread (user side) | 0.2 | adding it alone costs the stripped program +10 ns (an event a message) |
| the queues to and from the application's threads | 0.0 | in the figure above (rings between two threads) |
| looking for work when there was none (spinning) | 1.9 | its threads spin |
| **not accounted for**: the kernel beside those two calls (futex, wake-ups, context switches, page faults) | 35 | its threads spin: none |
| **not accounted for**: library code that no rule names, and the application's on this thread | 0.0 | - |
| **the thread, on CPU or waiting for a mutex** | **161** | 105 ns busy |

Of the 305 ns between two messages the thread is on CPU or waiting for a mutex for 161; **144 are not accounted for**: idle, or waiting for something that is not a mutex (datagrams to arrive, the other threads).

Every thread of both processes, by the same rules (`tools/profile/cost_split.py`):

| | req peer-gen | req mdp-engine | resp mdp-engine | resp peer-rx | req peer-evt | all |
| --- | --- | --- | --- | --- | --- | --- |
| idle: looking for work | 0 | 7 | 2 | 3 | 33 | 45 |
| clock reads | 39 | 6 | 2 | 21 | 11 | 80 |
| allocation and free | 0 | 0 | 0 | 32 | 0 | 32 |
| wake-ups and waits | 6 | 1 | 0 | 0 | 0 | 7 |
| lock and unlock | 74 | 3 | 0 | 0 | 42 | 119 |
| statistics | 0 | 6 | 2 | 0 | 1 | 9 |
| shared_ptr counts | 17 | 9 | 0 | 0 | 0 | 26 |
| queues between threads | 1 | 14 | 0 | 0 | 0 | 15 |
| confirmations | 0 | 26 | 19 | 0 | 0 | 45 |
| containers and lookups | 6 | 8 | 8 | 0 | 0 | 21 |
| datagrams: parse, build, hand over | 0 | 40 | 36 | 0 | 0 | 76 |
| library calls: other | 22 | 0 | 0 | 23 | 8 | 52 |
| the application | 55 | 0 | 0 | 21 | 52 | 128 |
| user, together | 220 | 121 | 69 | 101 | 147 | 657 |
| kernel: sendmmsg and recvmmsg | 0 | 143 | 57 | 0 | 0 | 200 |
| kernel: the rest | 60 | 16 | 35 | 40 | 134 | 286 |
| kernel, together | 60 | 159 | 92 | 40 | 134 | 486 |
| on CPU, together | 280 | 279 | 161 | 141 | 281 | 1143 |
| off CPU: waiting for a mutex | 65 | 2 | 0 | 1 | 29 | 97 |
| on CPU or waiting for a mutex | 346 | 281 | 161 | 142 | 310 | 1240 |
