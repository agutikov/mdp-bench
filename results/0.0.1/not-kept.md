# Tried or considered, and not made

Changes of the data path that are not in version 0.0.1, so that one is taken up again only on a new reason. Most were judged by the quick set on the host of [these measurements](README.md).

| Change | Why not |
| --- | --- |
| the delay of a repeated confirmation as a key of its own | No rate moved at 300 ms; not taken again: no point of the set has the loss that makes a repeat. |
| a block sent from the payload instead of copied into the send slot | Moved no rate; the block lists of large messages do what it did. |
| payload buffers from free lists by size class | The lists were state of the process, which the library has none of; a message of one datagram is no `mdp::buffer` on the data path, so what they pooled is not there. |
| pooled size-class payload buffers (considered before the memory budget) | Below the threshold of a change by construction; the library's slots and blocks took its place. |
| the work split between more threads | A stripped program with the engine's design: each split alone loses about a tenth, both gain nothing. |
| link-time optimization | Tried with the batch calls: no gain. |
| `-march=native` | No profile entry behind it, and the comparison with the competitors holds both sides to the same flags. |
| other layouts and publication of the queues and blocks, the delivery queue published in groups, 4096 in flight | Tried with the batch calls: no gain; the code is not kept. |
| the cost of the scheduler's round per peer, the filter's branch, the confirmation cadence, a second sender thread | Each below a tenth of the time of its thread. |
| range entries in confirmations | A change of the wire format. |
| a retransmission timeout from the round trip, and an entry that reports a gap | A protocol change; early retransmission covers the loss that later ids reveal. |
| per-peer traffic counters can be switched off | The counters stay on and the switch was removed: switching them off moved no rate beyond its threshold. |
| other ways of waiting before a send | No value was better at a throughput point beyond its threshold with the offloads on. The values were removed. |
