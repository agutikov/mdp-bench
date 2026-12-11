# The protocol alone: `raw_mdp`

A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. `raw_mdp` ([raw-programs.md](../../docs/raw-programs.md)) is a stripped program with the library's windows: what each part of such a design costs, apart from the library. 1 KiB messages, 3 rounds, medians. Take it again: `tools/bench/ladder.py take`.

## Each thing added on its own

`raw_mdp`, one thread a side with the library's windows; one switch at a time. The step is against the row without it. `reading in place` takes a copy away, so its step is negative.

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| *read against:* with the library's windows, confirmations and watermark; one thread a side | 9.21 M (9.17..9.27) | 109 | - | 108 / 97 | sender protocol 108 |
| a clock read for every datagram | 8.33 M (8.32..8.38) | 120 | +11 | 120 / 107 | sender protocol 120 |
| the statistics counted for every datagram | 7.47 M (7.43..7.48) | 134 | +25 | 134 / 126 | sender protocol 134 |
| an uncontended mutex for every message | 8.74 M (8.68..8.74) | 114 | +6 | 114 / 105 | sender protocol 114 |
| a queued event for every delivered message | 8.45 M (8.45..8.48) | 118 | +10 | 118 / 96 | sender protocol 118 |
| an allocation for every message on both sides | 5.26 M (5.25..5.27) | 190 | +82 | 190 / 94 | sender protocol 190 |
| send() copies the application's bytes | 8.37 M (8.36..8.38) | 119 | +11 | 119 / 95 | sender protocol 119 |
| all 1 KiB written by the sender and read by the receiver | 7.83 M (7.78..8.04) | 128 | +19 | 117 / 128 | receiver protocol 128 |
| CRC-32C of every datagram | 7.60 M (7.47..7.62) | 132 | +23 | 132 / 106 | sender protocol 132 |
| the message read in the receive slot (one copy less) | 9.28 M (9.24..9.32) | 108 | -1 ~ | 108 / 86 | sender protocol 108 |
| a thread with nothing to do sleeps on its socket | 9.14 M (9.13..9.20) | 109 | +1 ~ | 109 / 98 | sender protocol 109 |
| clock, statistics, mutex, event and allocation together | 3.98 M (3.97..4.00) | 251 | +143 | 251 / 129 | sender protocol 251 |

## Thread forms

An application thread and a protocol thread a side; the last rows add what the single-message calls cost by their shape. The step is against the plain two-thread form.

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| an application thread and a protocol thread a side | 8.57 M (8.48..8.59) | 117 | - | 121 / 112 | sender protocol 117 |
| two threads, all bytes written and read | 8.39 M (8.37..8.51) | 119 | +3 ~ | 154 / 142 | sender protocol 119 |
| two threads, all bytes, send() copies | 8.41 M (8.38..8.48) | 119 | +2 | 169 / 138 | sender protocol 119 |
| two threads, sleeping when idle | 8.41 M (8.37..8.53) | 119 | +2 ~ | 124 / 114 | sender protocol 119 |
| two threads with the checksum | 7.08 M (7.07..7.24) | 141 | +25 | 146 / 120 | sender protocol 141 |
| a third thread on the sender that only calls sendmmsg | 9.76 M (9.24..9.87) | 103 | -14 | 113 / 106 | receiver protocol 101 |
| a third thread on the receiver that only calls recvmmsg | 8.27 M (8.16..8.28) | 121 | +4 | 125 / 148 | sender protocol 121 |
| both of them | 12.52 M (11.97..12.53) | 80 | -37 | 122 / 135 | receiver protocol 79 |
| two threads and the costs of the single-message calls: bytes written and read, a mutex, a copy on send, an owned buffer on receive, events by batch | 8.30 M (8.13..8.32) | 121 | +4 | 170 / 198 | sender protocol 120 |
| the same with the clock and the statistics for every datagram | 6.45 M (6.29..6.47) | 155 | +38 | 205 / 198 | sender protocol 155 |

## Batches, datagrams in flight, send slots

The step is against 62 datagrams a message, 8 messages a call, 2048 in flight, 8192 slots.

| What | Messages/s (least..most) | ns a message | Step, ns | CPU ns, sender / receiver | Busiest thread, ns |
| --- | --- | --- | --- | --- | --- |
| *read against:* with the library's windows, confirmations and watermark; one thread a side | 9.21 M (9.17..9.27) | 109 | - | 108 / 97 | sender protocol 108 |
| 8 datagrams a message of the kernel | 4.24 M (4.17..4.25) | 236 | +127 | 236 / 215 | sender protocol 236 |
| 16 | 5.92 M (5.84..5.92) | 169 | +60 | 169 / 149 | sender protocol 169 |
| 32 | 7.68 M (7.65..7.69) | 130 | +22 | 130 / 115 | sender protocol 130 |
| one message a sendmmsg (62 datagrams) | 8.22 M (8.22..8.25) | 122 | +13 | 121 / 111 | sender protocol 121 |
| 1024 datagrams in flight (the base has 2048) | 9.28 M (9.17..9.29) | 108 | -1 ~ | 108 / 97 | sender protocol 108 |
| 4096 datagrams in flight | 9.26 M (8.98..9.33) | 108 | -1 ~ | 108 / 96 | sender protocol 108 |
| 65536 send slots (the base has 8192) | 7.24 M (7.11..7.26) | 138 | +30 | 138 / 102 | sender protocol 138 |

## Under loss

Datagrams dropped by the receiver; the timer is 200 ms. Counts are per million messages delivered.

| What | Messages/s (least..most) | Dropped on purpose | Sent again by the timer | Sent again early | Dropped at a full ring | Every id once |
| --- | --- | --- | --- | --- | --- | --- |
| 1 datagram in 100 000 lost, sent again by the timer only | 0.467 M (0.467..0.467) | 10.0 | 10.0 | 0 | 0 | yes |
| 1 in 100 000, sent again as soon as 64 later ids are confirmed | 9.21 M (9.17..9.23) | 10.0 | 0 | 10.0 | 0 | yes |
| 1 in 1000, timer only | 0.045 M (0.045..0.045) | 1000 | 1000 | 0 | 0 | yes |
| 1 in 1000, early | 8.99 M (8.93..9.01) | 1001 | 0 | 1001 | 0 | yes |
| 1 in 100, early | 8.11 M (8.07..8.12) | 10101 | 0.0 | 10101 | 0 | yes |

## With a slow consumer

The consumer takes 300 ns a message (it alone would give 3.33 M). Counts are per million messages delivered.

| What | Messages/s (least..most) | Dropped on purpose | Sent again by the timer | Sent again early | Dropped at a full ring | Every id once |
| --- | --- | --- | --- | --- | --- | --- |
| two threads, the consumer takes 300 ns a message, a full ring drops unconfirmed | 0.138 M (0.136..0.146) | 0 | 71250 | 0 | 71250 | yes |
| the same, confirmations held back while the ring is over half full | 2.90 M (2.89..2.90) | 0 | 0 | 0 | 0 | yes |
