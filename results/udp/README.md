# UDP over the loopback

A record of one take, not regenerated: take it again with the command it names. **Orientation only**: one laptop (i9-14900HX, Linux 7.3), the loopback, windows of seconds. Without MDP: what the kernel's UDP gives (`raw_mmsg`) and what the baseline `udp_mmsg` was tuned with ([raw-programs.md](../../docs/raw-programs.md), [baselines.md](../../docs/baselines.md)). The comparison with MDP is in [0.0.1/comparison.md](../0.0.1/comparison.md); all transports side by side at 64 B and 4 KiB are in [raw/](../raw/README.md).

## The raw level at 1 KiB

Messages of 1 KiB (datagrams of 1044 B, what MDP sends for 1 KiB). CPU is the busy time of the side's CPU, the loopback's softirq included, the receiver's from a second run with a blocking receive.

| What | Messages/s (least..most) | ns a message | CPU ns, sender / receiver | Loss |
| --- | --- | --- | --- | --- |
| raw_mmsg: UDP, datagrams of 1044 B, one message of the kernel each | 1.25 M (1.24..1.26) | 800 | 797 / 557 | 0.00 % |
| raw_mmsg: UDP_SEGMENT, 8 datagrams a message | 2.46 M (2.46..2.48) | 407 | 407 / 322 | 0.00 % |
| raw_mmsg: UDP_SEGMENT, 16 datagrams a message | 2.95 M (2.93..2.97) | 340 | 341 / 269 | 0.00 % |
| raw_mmsg: UDP_SEGMENT, 32 datagrams a message | 3.36 M (3.33..3.40) | 298 | 299 / 239 | 0.00 % |
| raw_mmsg: UDP_SEGMENT, 62 datagrams a message | 3.70 M (3.70..3.71) | 270 | 270 / 215 | 0.00 % |
| raw_mmsg: UDP_SEGMENT, 8 datagrams a message, with UDP_GRO | 6.19 M (6.16..6.21) | 162 | 161 / 116 | 0.00 % |
| raw_mmsg: UDP_SEGMENT, 16 datagrams a message, with UDP_GRO | 9.18 M (9.18..9.18) | 109 | 109 / 81 | 0.00 % |
| raw_mmsg: UDP_SEGMENT, 32 datagrams a message, with UDP_GRO | 11.97 M (11.93..11.98) | 84 | 84 / 64 | 0.00 % |
| raw_mmsg: UDP_SEGMENT, 62 datagrams a message, with UDP_GRO | 14.54 M (14.51..14.55) | 69 | 69 / 51 | 0.00 % |

## How `raw_mmsg` scales with threads

Received rate with 1 to 4 sender threads (rows) against 1 to 3 receiver threads (columns), each thread pinned to a core of its own, one window a cell. A sender thread of a loopback also runs the receive half of its datagrams in softirq on its own core. Take it again: `tools/bench/ladder.py take`.

### 64 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 1.26 M, loss 0.0 % | 1.28 M, loss 0.0 % | 1.26 M, loss 0.0 % |
| 2 | 1.98 M, loss 0.0 % | 2.12 M, loss 0.0 % | 2.10 M, loss 0.0 % |
| 3 | 3.00 M, loss 0.0 % | 3.28 M, loss 0.0 % | 3.23 M, loss 0.0 % |
| 4 | 3.81 M, loss 0.0 % | 3.60 M, loss 0.0 % | 3.61 M, loss 0.0 % |

### 1024 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 1.28 M, loss 0.0 % | 1.19 M, loss 0.0 % | 1.20 M, loss 0.0 % |
| 2 | 2.38 M, loss 0.0 % | 2.33 M, loss 0.0 % | 2.33 M, loss 0.0 % |
| 3 | 3.19 M, loss 0.0 % | 3.43 M, loss 0.0 % | 3.39 M, loss 0.0 % |
| 4 | 3.83 M, loss 0.0 % | 3.94 M, loss 0.0 % | 3.64 M, loss 0.0 % |

### 4096 B

| senders \ receivers | 1 | 2 | 3 |
| --- | --- | --- | --- |
| 1 | 1.05 M, loss 0.0 % | 0.988 M, loss 0.0 % | 0.971 M, loss 0.0 % |
| 2 | 1.85 M, loss 0.0 % | 1.89 M, loss 0.0 % | 1.91 M, loss 0.0 % |
| 3 | 2.55 M, loss 0.8 % | 2.78 M, loss 0.0 % | 2.75 M, loss 0.0 % |
| 4 | 2.72 M, loss 16.7 % | 3.08 M, loss 0.0 % | 2.91 M, loss 0.0 % |

### Which side needs the threads

At 1 KiB, one sender thread puts **1.28 M** datagrams a second into the receiver (its core 1.00 busy, of which softirq 0.41: the receive half of the loopback), and one receiver thread, fed by up to four senders, takes **3.83 M**. So on this host, over the loopback, **a receiver thread takes more than a sender thread gives: sending is what needs the threads**.

## Tuning of `udp_mmsg`, technique by technique

Each row is one technique against its base, six rounds taken alternately, the median of the received rate; `+` better beyond the threshold, `-` worse beyond it, `=` within; the threshold is twice the largest spread of the base against itself (`self-*` rows). A technique is kept when it is better beyond the threshold at a size and worse at none. Take a row again: `python3 tools/bench/ladder.py audit --table tools/bench/ladder_audit_competitors.toml --only NAME --force`.

| Row | Technique | Base | 1 KiB | 4 KiB | 64 KiB | 1 MiB | Thresholds | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `self-udp0` | the base against itself |  | spread 9.0 % | spread 2.6 % | spread 4.9 % | spread 18.6 % | 17.9 / 5.1 / 9.7 / 37.2 % | self |
| `self-udp1` | the base against itself |  | spread 5.4 % | spread 4.3 % | spread 12.2 % | spread 4.7 % | 10.8 / 8.7 / 24.3 / 9.3 % | self |
| `self-udp2` | the base against itself |  | spread 1.9 % | spread 0.8 % | spread 5.2 % | spread 1.1 % | 3.8 / 1.5 / 10.3 / 2.1 % | self |
| `self-udp0v` | the base against itself |  | spread 2.8 % | spread 1.1 % | spread 0.9 % | spread 0.7 % | 5.5 / 2.2 / 1.8 / 1.3 % | self |
| `udp-batch-2` | datagrams per call, 248 in place of 32 | `self-udp0` | +6.3 % (=) | +2.6 % (=) | +4.0 % (=) | +3.8 % (=) | 17.9 / 5.1 / 9.7 / 37.2 % | within at every size: not kept |
| `udp-gso-1` | UDP_SEGMENT: runs of datagrams of one size cut by the kernel, up to 62 a message | `self-udp0` | +163.6 % (+) | +97.0 % (+) | +91.5 % (+) | +40.3 % (+) | 17.9 / 5.1 / 9.7 / 37.2 % | better beyond at some size, worse at none: **kept** |
| `udp-gro-0` | UDP_GRO alone | `self-udp0` | -0.8 % (=) | -0.1 % (=) | +1.1 % (=) | +2.2 % (=) | 17.9 / 5.1 / 9.7 / 37.2 % | within at every size: not kept |
| `udp-gro-1` | UDP_GRO beside UDP_SEGMENT | `self-udp1` | +143.4 % (+) | +67.5 % (+) | +26.5 % (+) | +12.9 % (+) | 10.8 / 8.7 / 24.3 / 9.3 % | better beyond at some size, worse at none: **kept** |
| `udp-chunk-1` | the datagram as large as the loopback takes (64 000 B of payload) in place of 8 KiB | `self-udp2` | - | - | +3.4 % (=) | -0.4 % (=) | 10.3 / 2.1 % | within at every size: not kept |
| `udp-chunk-2` | the same datagram with 16 datagrams a call: the receive buffer of 4 MiB holds 65 of them | `self-udp2` | - | - | -4.1 % (=) | +52.2 % (+) | 10.3 / 2.1 % | better beyond at some size, worse at none: **kept** |
| `udp-batch-3` | datagrams per call, 1000 in place of 248 | `self-udp2` | +6.7 % (+) | -1.4 % (=) | -29.3 % (-) | -22.5 % (-) | 3.8 / 1.5 / 10.3 / 2.1 % | worse beyond at some size: not kept |
| `udp-gso-2` | up to 16 datagrams a message of the kernel in place of 62 | `self-udp2` | -24.8 % (-) | +0.4 % (=) | -1.8 % (=) | +0.2 % (=) | 3.8 / 1.5 / 10.3 / 2.1 % | worse beyond at some size: not kept |
| `udp-gso-1v` | UDP_SEGMENT and UDP_GRO with the payload written and checked | `self-udp0v` | +138.2 % (+) | +32.0 % (+) | +15.3 % (+) | +20.1 % (+) | 5.5 / 2.2 / 1.8 / 1.3 % | better beyond at some size, worse at none: **kept** |
